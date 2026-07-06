# Задание 1. Анализ и планирование

### 1. Описание функциональности монолитного приложения

**Управление отоплением:**

- Пользователь через веб-интерфейс может удалённо включать и выключать отопление в своём доме.
- Команды отправляются с сервера на модуль управления отоплением (датчик/реле), установленный в доме.
- Подключение модуля к системе выполняется специалистом компании при выезде — самостоятельное подключение пользователем невозможно.

**Мониторинг температуры:**

- Пользователи могут просматривать актуальную температуру в веб-интерфейсе.
- Система поддерживает получение данных о температуре с датчиков, установленных в домах.
- Запросы инициируются сервером: сервер опрашивает датчики синхронно.

**Дополнительное поведение:**

- При включении модуля отопления датчики автоматически регистрируются в системе.
- Все данные о пользователях, домах и устройствах хранятся в единой БД.

### 2. Анализ архитектуры монолитного приложения

- Язык программирования: Go.
- База данных: PostgreSQL.
- Взаимодействие: синхронное, сервер последовательно обрабатывает запросы пользователей и опрашивает датчики.
- Масштабируемость: ограниченная, нельзя масштабировать отдельные части.
- Развёртывание: не гибкое, требует остановки всего приложения при обновлении.
- Интеграция с устройствами: прямое управление от сервера к датчику, без асинхронных очередей и событий.

### 3. Определение доменов и границы контекстов

| Домен                                    | Описание                                                      |
| ---------------------------------------- | ------------------------------------------------------------- |
| **Управление пользователями и доступом** | Регистрация, аутентификация, привязка пользователей к домам   |
| **Управление отоплением**                | Включение/выключение отопления, просмотр температуры          |
| **Управление устройствами**              | Регистрация, инвентаризация и жизненный цикл устройств        |
| **Мониторинг и телеметрия**              | Сбор, хранение и отображение показаний температуры с датчиков |

### 4. Проблемы монолитного решения

- Сложно добавлять новые типы устройств (освещение, ворота, камеры) без роста монолита.
- Нет самообслуживания: подключение устройств требует выезда специалиста.
- Односторонняя (от сервера к устройствам) модель опроса датчиков не масштабируется при росте числа устройств.
- Единая точка отказа: падение монолита останавливает всю систему.
- Развёртывание блокирует обновления для всех пользователей одновременно.
- Тесная связанность компонентов затрудняет независимую разработку и тестирование.

### 5. Визуализация контекста системы — диаграмма С4

![Warmhouse Context Diagram](diagrams/img/01_context.png)

Исходный файл puml: [ссылка](diagrams/src/01_context.puml)



# Задание 2. Проектирование микросервисной архитектуры

**Диаграмма контейнеров (Containers)**

![02_container](diagrams/img/02_container.png)

Исходный файл puml: [ссылка](diagrams/src/02_container.puml)

**Диаграмма компонентов (Components)**

1. User Service.

![03_component_user_service](diagrams/img/03_component_user_service.png)

Исходный файл puml: [ссылка](diagrams/src/03_component_user_service.puml)

2. Device Service.

![04_component_device_service](diagrams/img/04_component_device_service.png)

Исходный файл puml: [ссылка](diagrams/src/04_component_device_service.puml)

3. Telemetry Service.

![05_component_telemetry_service](diagrams/img/05_component_telemetry_service.png)

Исходный файл puml: [ссылка](diagrams/src/05_component_telemetry_service.puml)

4. Automation Service.

![06_component_automation_service](diagrams/img/06_component_automation_service.png)

Исходный файл puml: [ссылка](diagrams/src/06_component_automation_service.puml)

**Диаграмма кода (Code)**

![07_code_class_device_domain](diagrams/img/07_code_class_device_domain.png)

Исходный файл puml: [ссылка](diagrams/src/07_code_class_device_domain.puml)



# Задание 3. Разработка ER-диаграммы

![08_er_diagram](diagrams/img/08_er_diagram.png)

Исходный файл puml: [ссылка](diagrams/src/08_er_diagram.puml)



# Задание 4. Создание и документирование API

### 1. Тип API

Для экосистемы «Тёплый дом» используются два типа API:

| Тип | Где применяется | Обоснование |
|---|---|---|
| **REST API (OpenAPI 3.0)** | User, Device, Telemetry, Automation Service | Синхронное взаимодействие, когда клиенту нужен немедленный ответ: аутентификация, регистрация устройств, отправка команд, запрос телеметрии, управление сценариями. Соответствует архитектуре из задания 2 (API Gateway → сервисы по REST). |
| **AsyncAPI 2.6** | Message Broker (события между сервисами) | Асинхронное взаимодействие без ожидания ответа: push-телеметрия от Device Service, подписка Telemetry и Automation Service на события. Заменяет pull-модель монолита на event-driven архитектуру. |

**Распределение по сервисам:**

- **User Service** — REST: аутентификация, дома, проверка прав (в т.ч. для других сервисов).
- **Device Service** — REST: CRUD устройств, команды; Async: публикация событий `DeviceRegistered`, `DeviceStateChanged`, `TelemetryReceived`.
- **Telemetry Service** — REST: чтение показаний; Async: подписка на `TelemetryReceived`.
- **Automation Service** — REST: CRUD сценариев; Async: подписка на `TelemetryReceived`, вызов Device Service по REST для выполнения действий.

### 2. Документация API

#### REST API (OpenAPI)

| Микросервис | Файл | Эндпоинты |
|---|---|---|
| User Service | [`api_docs/user-service.openapi.yaml`](api_docs/user-service.openapi.yaml) | `POST /auth/login`, `GET /users/me`, `POST /houses`, `GET /houses/{houseId}`, `POST /access/validate` |
| Device Service | [`api_docs/device-service.openapi.yaml`](api_docs/device-service.openapi.yaml) | `GET /devices/{deviceId}`, `POST /devices`, `PATCH /devices/{deviceId}/status`, `POST /devices/{deviceId}/command`, `GET /houses/{houseId}/devices` |
| Telemetry Service | [`api_docs/telemetry-service.openapi.yaml`](api_docs/telemetry-service.openapi.yaml) | `GET /devices/{deviceId}/telemetry/latest`, `GET /devices/{deviceId}/telemetry`, `GET /houses/{houseId}/telemetry` |
| Automation Service | [`api_docs/automation-service.openapi.yaml`](api_docs/automation-service.openapi.yaml) | `POST /scenarios`, `GET /scenarios/{scenarioId}`, `PATCH /scenarios/{scenarioId}`, `DELETE /scenarios/{scenarioId}`, `GET /houses/{houseId}/scenarios` |

#### AsyncAPI (события)

| Описание | Файл | Каналы |
|---|---|---|
| События Message Broker | [`api_docs/events.asyncapi.yaml`](api_docs/events.asyncapi.yaml) | `device.registered`, `device.state.changed`, `telemetry.received` |

# Задание 5. Работа с docker и docker-compose

Создано приложение temperature-api на Python.

Приложение упаковано в Docker и добавлено в docker-compose.

База данных добавлена в docker-compose, указан скрпт инициализации.
