
# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is a food-ordering application built using FastAPI, a web frontend, and the Model Context Protocol (MCP).

The system provides restaurant discovery, menu browsing, cart management, user authentication, and order management through REST APIs and MCP tools.

## 2. Architecture Diagram

```mermaid
flowchart TD
    U[User] --> F[Frontend - HTML CSS JavaScript]

    F --> A[FastAPI Backend]

    A --> AUTH[Authentication and JWT]
    A --> R[Restaurant API]
    A --> D[Dish API]
    A --> C[Cart API]
    A --> O[Order API]
    A --> E[Evaluation Token API]

    A --> DB[(SQLite Database)]
    R --> CSV[Restaurant Dataset]
    D --> CSV2[Dish Dataset]

    F --> G[Genie Chat Interface]
    G --> M[MCP Server - Streamable HTTP]

    M --> T1[search_restaurants]
    M --> T2[get_menu]
    M --> T3[add_to_cart]
    M --> T4[view_cart]
    M --> T5[preview_order]
    M --> T6[place_order]
    M --> T7[track_order]
    M --> T8[cancel_order]
```

## 3. Main Components

### Frontend
- Built with HTML, CSS, and JavaScript.
- Provides the chat interface.
- Displays restaurant and menu information.
- Supports cart interaction and order tracking.
- Communicates with the FastAPI backend.

### Backend
- Built using FastAPI.
- Exposes REST endpoints for authentication, users, restaurants, dishes, carts, and orders.
- Validates user requests.
- Handles business logic and database operations.

### Authentication
- Passwords are hashed using Argon2.
- JWT tokens are used for authentication.
- Protected endpoints identify users through their tokens.

### Database
- SQLite is used with SQLAlchemy ORM.
- Stores user, cart, and order-related information.
- Restaurant and dish catalogues are loaded from CSV datasets.

### MCP Server
- Built using the MCP Python SDK.
- Exposes eight food-ordering tools.
- Uses Streamable HTTP transport.
- Uses authenticated user context for MCP operations.

## 4. Data Model

The main logical entities are:

| Entity | Purpose |
|---|---|
| User | Stores account and food preferences |
| Cart | Stores a user's selected dishes |
| Cart Item | Stores dish and quantity information |
| Order | Stores order details and status |
| Order Item | Stores dishes included in an order |
| Restaurant | Restaurant catalogue information |
| Dish | Menu and dietary information |

Relationships:

- A user can have cart items and multiple orders.
- A cart contains multiple selected dishes.
- An order contains one or more order items.
- Each dish belongs to a restaurant.

## 5. API Design

The backend exposes REST endpoints for:

- Authentication and user management.
- Restaurant discovery.
- Dish and menu retrieval.
- Cart operations.
- Order placement, retrieval, status updates, and cancellation.
- Evaluation token generation.

API documentation is available through FastAPI Swagger UI at `/docs`.

## 6. MCP Tool Design

The MCP server exposes these tools:

| Tool | Responsibility |
|---|---|
| search_restaurants | Find restaurants |
| get_menu | Retrieve restaurant menus |
| add_to_cart | Add dishes to a cart |
| view_cart | Retrieve cart contents |
| preview_order | Preview an order |
| place_order | Place an order using confirmation |
| track_order | Retrieve order status |
| cancel_order | Cancel an eligible order |

## 7. Order Lifecycle

```text
PLACED
   |
ACCEPTED
   |
PREPARING
   |
OUT_FOR_DELIVERY
   |
DELIVERED
```

Orders may also be cancelled when their current status permits cancellation.

## 8. Design Decisions and Trade-offs

- FastAPI provides a lightweight API framework with automatic OpenAPI documentation.
- SQLite simplifies local development and initial deployment.
- CSV datasets provide a straightforward way to load restaurant and dish catalogue information.
- JWT supports stateless authentication.
- MCP enables food-ordering functionality to be exposed as reusable tools.
- The current deployment uses free-tier hosting, which can introduce cold starts and storage limitations.

## 9. Security Considerations

- Passwords are stored as hashes.
- Protected endpoints require authentication.
- User-specific data access is checked by backend operations.
- Environment secrets must not be committed to GitHub.
- Restaurant descriptions and external content should be treated as untrusted data.

## 10. Deployment

The application is deployed using Render.

- Frontend: Static Site
- Backend: Python Web Service
- API documentation: FastAPI Swagger UI
- MCP transport: Streamable HTTP

## 11. Current Limitations

- The current chat interface uses basic keyword-based request handling rather than a fully integrated LLM agent.
- Remote MCP connectivity still requires final verification.
- Dietary filtering and complete order-confirmation enforcement require further testing.
- SQLite persistence on the free hosting environment is limited.

---

**Project:** Twiggy Genie  
**Challenge:** India AI Open — AI Engineer Build, Round 2
