Team Members

This project was developed collaboratively as part of a semester-based academic project. We both team members worked together throughout the semester and contributed to planning, development, testing, and integration of the system.

Group Members:

1. Waleed Younis
2. Muhammad Salman



Apartment Booking System – Microservices Architecture

Overview

The Apartment Booking Systemis a Python-based microservices application designed to manage apartments, bookings, and availability searches. The system follows a microservices architecture with asynchronous communication using RabbitMQ and persistent storage using MySQL. All services are containerized and orchestrated using Docker Compose.

This project demonstrates service-to-service communication, event-driven architecture, and scalable backend design.

Microservices Overview

The project consists of three core microservices and an API Gateway:

1. Apartment Service

* Manages apartment data
* Add new apartments
* Remove existing apartments
* Maintains a list of available apartments
* Listens for booking confirmation and cancellation events via RabbitMQ

2. Booking Service

* Handles apartment bookings
* Create bookings using From Date and To Date
* Generates a unique booking ID for each booking
* Cancel bookings
* Check booking status
* Publishes booking events to RabbitMQ

3. Search Service

* Searches apartment availability
* Checks if an apartment is available for given dates
* Allows updating booking dates
* Consumes booking-related events to keep availability in sync

4. API Gateway

* Acts as a single entry point for clients
* Routes requests to appropriate microservices
* Handles notifications and test endpoints

Architecture Diagram (High Level)

```
Client
  |
  v
API Gateway
  |
  |-------------------------------
  |              |              |
Apartment     Booking        Search
 Service       Service        Service
  |              |              |
  ----------- RabbitMQ ----------
                 |
               MySQL


Tech Stack

| Technology     | Description           |
| -------------- | --------------------- |
| Python         | Backend services      |
| FastAPI        | API framework         |
| MySQL          | Relational database   |
| RabbitMQ       | Message broker        |
| Docker         | Containerization      |
| Docker Compose | Service orchestration |

Project Structure

apartment-booking-system/
│
├── api-gateway/
│   ├── notification_service.py
│   ├── test_service.py
│   └── .env
│
├── apartment-service/
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── booking_consumer.py
│   ├── booking_confirmation_consumer.py
│   ├── rabbitmq.py
│   └── .env
│
├── booking-service/
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── schemas.py
│   ├── rabbitmq.py
│   └── .env
│
├── search-service/
│   ├── main.py
│   ├── models.py
│   ├── rabbitmq.py
│   └── .env
│
├── shared/
│   ├── events.py
│   ├── schemas.py
│   ├── utils.py
│   └── rabbitmq.py
│
└── docker-compose.yml
```

Communication Pattern

* Synchronous: REST APIs (FastAPI)
* Asynchronous: RabbitMQ events

  * Booking Created
  * Booking Cancelled
  * Booking Confirmed



Getting Started

Prerequisites

Make sure you have the following installed:

* Docker
* Docker Compose
* Git

---

Running the Application

1. Clone the repository

   ```bash
   git clone <your-repository-url>
   cd apartment-booking-system
   ```

2. Start all services

   ```bash
   docker-compose up --build
   ```

3. Access the services

   * API Gateway: `http://localhost:<gateway_port>`
   * Apartment Service: `http://localhost:<apartment_port>`
   * Booking Service: `http://localhost:<booking_port>`
   * Search Service: `http://localhost:<search_port>`

*(Ports are configured in `docker-compose.yml` and `.env` files.)*

---

Environment Variables

Each service contains a `.env` file for configuration. Common variables include:

```env
MYSQL_HOST=db
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=password
MYSQL_DATABASE=apartment_db

RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
```

Booking Workflow

1. Apartment is added using Apartment Service
2. Booking Service creates a booking using apartment ID and date range
3. Booking ID is generated and published to RabbitMQ
4. Search Service updates availability
5. Apartment Service listens for confirmation or cancellation
6. Booking status can be queried or canceled

Testing

* Use Postman or cURL to test APIs
* Swagger UI available at:

  ```
  http://localhost:<service_port>/docs
  ```

Future Improvements

* Authentication & Authorization (JWT)
* Frontend UI
* Kubernetes deployment
* Caching with Redis
* Centralized logging & monitoring

Contribution

1. Fork the repository
2. Create a new feature branch
3. Commit changes
4. Open a pull request
