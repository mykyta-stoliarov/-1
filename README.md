# Лабораторна робота №1: Архітектурний рефакторинг та SOLID

**Дисципліна:** Програмна інженерія (Software Engineering)
**Варіант 4:** система управління складом, клас `InventoryOrderProcessor`
**Виконав:** Столяров Микита Андрійович, група МФ-51
**Мова:** Python 3.10+ (без сторонніх бібліотек)

## Запуск

```bash
python main.py                                  # демонстрація (завдання 2 і 3)
python -m unittest discover -s tests -v         # модульні тести
```

## Структура репозиторію

```
legacy/inventory_order_processor.py   # вихідний код до рефакторингу (God Object)
inventory/
  models.py                           # OrderItem, RestockOrder, PaymentResult
  validation.py                       # OrderValidator, NonEmptyOrderValidator
  discounts/                          # DiscountStrategy + VIP, Standard, Corporate*
  payments/                           # PaymentProcessor + CreditCard, Crypto, PayPal*
  repositories/                       # OrderRepository + MySQL, InMemory
  notifications/                      # Notifier + Email, SMS*
  services/order_service.py           # OrderService (DI через конструктор)
main.py                               # composition root: збирання залежностей
tests/test_order_service.py           # модульні тести
```
`*` — класи, додані в завданні 3 (нові файли, жоден наявний клас не змінено).

---

## Завдання 1. Аналіз та Code Review

Аналізується клас `InventoryOrderProcessor` (файл `legacy/inventory_order_processor.py`).
Номери рядків нижче вказано за цим файлом.

### S — Single Responsibility Principle (порушено)

Метод `process_order` (рядки 12–39) виконує п'ять різних обов'язків:

| Рядки | Обов'язок | Хто може ініціювати зміну |
|---|---|---|
| 14–15 | валідація замовлення | бізнес-аналітик (нові правила) |
| 18–24 | розрахунок знижки постачальника | відділ закупівель |
| 27–32 | оплата (Stripe, Coinbase) | фінансовий відділ / зміна платіжного API |
| 35 | збереження в MySQL | DBA / зміна СУБД |
| 38–39 | e-mail менеджеру складу | зміна каналу сповіщень |

**Чому це проблема.** Клас має п'ять причин для змін. Будь-яка правка (наприклад,
перехід з MySQL на PostgreSQL) зачіпає код оплати й знижок, тому зростає ризик
регресій і конфліктів злиття, коли над класом працюють кілька розробників.
Протестувати розрахунок знижки окремо не можна, бо метод одразу «платить»,
«пише в БД» і «надсилає листи».

### O — Open/Closed Principle (порушено)

* Рядки 18–22: ланцюжок `if/elif` за `order.contract_type`. Щоб додати тип контракту
  `Corporate`, доведеться **змінювати** наявний метод.
* Рядки 27–32: ланцюжок `if/elif` за `payment_type`. Для PayPal знову треба
  редагувати той самий метод.
* Рядки 38–39: канал сповіщення (e-mail) жорстко вписаний у код, тож заміна на SMS теж
  потребує змін.

**Чому це проблема.** Кожне розширення вимагає правки вже протестованого коду. Розгалуження
розростаються, а помилка в новій гілці може зламати старі. Крім того, невідомий
`payment_type` (наприклад, `"PayPal"`) **мовчки пропускається**: оплата не
відбувається, але замовлення все одно «зберігається» і менеджер отримує
лист про успіх. Це прихована логічна помилка.

### L — Liskov Substitution Principle (прямого порушення немає)

У коді немає ієрархій наслідування, тож порушити LSP формально нічим. Проблема в
іншому: замість поліморфізму використано перевірки рядків (`payment_type == "CreditCard"`).
Через це немає абстракцій, які можна було б підставляти одна замість одної. Знижку
повертають «магічні числа» типу `float`, а не об'єкт зі спільним контрактом.
Після рефакторингу всі реалізації `PaymentProcessor`, `DiscountStrategy`,
`Notifier` і `OrderRepository` взаємозамінні: сервіс працює з будь-якою з них
(це перевіряє тест `test_paypal_is_substitutable`).

### I — Interface Segregation Principle (порушено опосередковано)

Клас надає один «товстий» метод, у якому злито п'ять різних можливостей. Клієнт,
якому потрібно лише порахувати суму зі знижкою (наприклад, для попереднього
перегляду замовлення), не може цього зробити без оплати, запису в БД і відправки
листа. Явних інтерфейсів немає взагалі, тому немає й вузьких контрактів
для окремих клієнтів.

### D — Dependency Inversion Principle (порушено)

* Рядки 27–32: високорівнева бізнес-логіка безпосередньо залежить від конкретних
  платіжних провайдерів (Stripe, Coinbase).
* Рядок 35: залежність від конкретної СУБД (MySQL).
* Рядки 38–39: залежність від конкретного каналу (e-mail).
* Залежності створюються та викликаються всередині методу, ззовні їх не передають.

**Чому це проблема.** Модуль верхнього рівня (процес замовлення) залежить від деталей
нижнього рівня. Їх неможливо замінити на тестові заглушки (mock/fake), тому
модульні тести без реальних Stripe, MySQL і SMTP написати не можна. Будь-яка
зміна інфраструктури вимагає правки бізнес-логіки.

### Додаткові «запахи» коду

* **God Object** / **Long Method**: увесь процес в одному методі.
* **Magic numbers / strings**: `0.2`, `0.05`, `"VIP"`, `"CreditCard"`.
* `float` для грошей: можливі помилки округлення (після рефакторингу `Decimal`).
* Загальне `Exception` замість доменного винятку.

---

## Завдання 2. Рефакторинг

| Відповідальність | Абстракція | Реалізації |
|---|---|---|
| валідація | `OrderValidator` | `NonEmptyOrderValidator` |
| знижка (Strategy) | `DiscountStrategy` | `VipContractDiscount`, `StandardContractDiscount`, `NoDiscount` |
| оплата | `PaymentProcessor` | `CreditCardPaymentProcessor`, `CryptoPaymentProcessor` |
| збереження | `OrderRepository` | `MySQLOrderRepository`, `InMemoryOrderRepository` |
| сповіщення | `Notifier` | `EmailNotifier` |
| координація | — | `OrderService` |

`OrderService` імпортує **лише абстракції**, а всі реалізації отримує через конструктор:

```python
class OrderService:
    def __init__(self, validator: OrderValidator,
                 discount_strategies: Iterable[DiscountStrategy],
                 payment_processors: Iterable[PaymentProcessor],
                 repository: OrderRepository,
                 notifier: Notifier,
                 default_discount: DiscountStrategy = NoDiscount()): ...
```

Стратегії знижок і платіжні процесори передаються списком. Сервіс сам будує з них
словники за ключем (`contract_type`, `method`), тому `if/elif` більше не потрібні.
Конкретні класи створюються лише в `main.py` (composition root). Те, що в
`order_service.py` немає імпортів конкретних реалізацій, автоматично перевіряє тест
`test_order_service_imports_only_abstractions`.

## Завдання 3. Розширення функціоналу (перевірка OCP)

Додано **лише нові файли**:

1. `inventory/discounts/corporate.py`: `CorporateContractDiscount` (тип контракту `Corporate`, знижка 30 %).
2. `inventory/payments/paypal.py`: `PayPalPaymentProcessor`.
3. `inventory/notifications/sms.py`: `SmsNotifier` (замість e-mail).

Перевірити це можна історією комітів: у коміті завдання 3 в пакеті `inventory/` немає жодного
зміненого рядка, лише три нові файли.

```
$ git diff --stat HEAD~1 HEAD -- inventory
 inventory/discounts/corporate.py | 16 ++++++++++++++++
 inventory/notifications/sms.py   | 13 +++++++++++++
 inventory/payments/paypal.py     | 15 +++++++++++++++
 3 files changed, 44 insertions(+)
```

Нові модулі підключаються в клієнтському коді (`main.py`):

```python
service = OrderService(
    validator=NonEmptyOrderValidator(),
    discount_strategies=[VipContractDiscount(), StandardContractDiscount(),
                         CorporateContractDiscount()],          # new
    payment_processors=[CreditCardPaymentProcessor(), CryptoPaymentProcessor(),
                        PayPalPaymentProcessor()],              # new
    repository=MySQLOrderRepository("mysql://warehouse_db"),
    notifier=SmsNotifier(gateway="TurboSMS"),                   # new
)
service.process_order(corp_order, "PayPal")
```

Результат запуску `python main.py` (сума позицій 20 000 грн: VIP −20 %, Standard −5 %, Corporate −30 %):

```
=== Base configuration (behaviour of the legacy class) ===
[Stripe] Processing credit card payment for 16000.00 UAH
[MySQL] Saving restock order R-1001 (supplier: Paper&Co LLC, total: 16000.00)
[Email] noreply@warehouse.ua -> manager@warehouse.ua: Restock order R-1001 is processed, total 16000.00 UAH.

[Coinbase] Processing crypto payment for 19000.00 UAH
[MySQL] Saving restock order R-1002 (supplier: PackPro LLC, total: 19000.00)
[Email] noreply@warehouse.ua -> manager@warehouse.ua: Restock order R-1002 is processed, total 19000.00 UAH.

=== Extended configuration (Task 3: Corporate + PayPal + SMS) ===
[PayPal] Processing PayPal payment for 14000.00 UAH
[MySQL] Saving restock order R-2001 (supplier: MegaSupply Corp, total: 14000.00)
[SMS via TurboSMS] -> +380501234567: Restock order R-2001 is processed, total 14000.00 UAH.

=== Error handling ===
Rejected: Restock order R-2002 is empty
```

## Завдання 4. UML-діаграма класів

```mermaid
classDiagram
    direction LR

    class OrderService {
        -OrderValidator _validator
        -dict~str, DiscountStrategy~ _discounts
        -dict~str, PaymentProcessor~ _payments
        -OrderRepository _repository
        -Notifier _notifier
        +calculate_total(order) Decimal
        +process_order(order, payment_method) PaymentResult
    }

    class OrderValidator {
        <<interface>>
        +validate(order)
    }
    class NonEmptyOrderValidator

    class DiscountStrategy {
        <<interface>>
        +contract_type str
        +rate() Decimal
        +apply(subtotal) Decimal
    }
    class NoDiscount
    class VipContractDiscount
    class StandardContractDiscount
    class CorporateContractDiscount

    class PaymentProcessor {
        <<interface>>
        +method str
        +pay(order, amount) PaymentResult
    }
    class CreditCardPaymentProcessor
    class CryptoPaymentProcessor
    class PayPalPaymentProcessor

    class OrderRepository {
        <<interface>>
        +save(order, total)
        +get_total(order_id) Decimal
    }
    class MySQLOrderRepository
    class InMemoryOrderRepository

    class Notifier {
        <<interface>>
        +notify(order, message)
    }
    class EmailNotifier
    class SmsNotifier

    class RestockOrder {
        +id str
        +supplier str
        +contract_type str
        +items list~OrderItem~
        +manager_email str
        +manager_phone str
        +subtotal Decimal
    }
    class OrderItem {
        +sku str
        +name str
        +price Decimal
    }

    OrderService ..> OrderValidator : depends on
    OrderService ..> DiscountStrategy : depends on
    OrderService ..> PaymentProcessor : depends on
    OrderService ..> OrderRepository : depends on
    OrderService ..> Notifier : depends on
    OrderService ..> RestockOrder : uses

    OrderValidator <|.. NonEmptyOrderValidator
    DiscountStrategy <|.. NoDiscount
    DiscountStrategy <|.. VipContractDiscount
    DiscountStrategy <|.. StandardContractDiscount
    DiscountStrategy <|.. CorporateContractDiscount
    PaymentProcessor <|.. CreditCardPaymentProcessor
    PaymentProcessor <|.. CryptoPaymentProcessor
    PaymentProcessor <|.. PayPalPaymentProcessor
    OrderRepository <|.. MySQLOrderRepository
    OrderRepository <|.. InMemoryOrderRepository
    Notifier <|.. EmailNotifier
    Notifier <|.. SmsNotifier
    RestockOrder *-- OrderItem
```

Пунктирні стрілки з трикутником позначають **реалізацію** (Realization) інтерфейсу.
Пунктирні стрілки з відкритим наконечником позначають **залежність** (Dependency)
`OrderService` від абстракцій. Класи `CorporateContractDiscount`, `PayPalPaymentProcessor`
і `SmsNotifier` додано в завданні 3. Діаграма також є у файлі `docs/uml_class_diagram.png`.
