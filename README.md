
# 🍔 Twiggy Genie
### AI-Powered Food Ordering Assistant using Model Context Protocol (MCP)

Twiggy Genie is an AI-powered food ordering application that helps users discover restaurants, explore menus, manage carts, and interact with food-ordering services through an MCP-based architecture.

## 🚀 Live Application

- **Frontend:** https://twiggy-genie-frontend-bxm4.onrender.com
- **Backend API:** https://twiggy-genie-v74s.onrender.com
- **API Documentation:** https://twiggy-genie-v74s.onrender.com/docs
- **MCP Endpoint:** https://twiggy-genie-v74s.onrender.com/mcp

## ✨ Features

### Authentication
- User registration and login.
- Password hashing.
- JWT-based authentication.
- User-specific profiles.

### Restaurant Discovery
- Browse restaurants across supported cities.
- Search restaurants by city and cuisine.
- View restaurant details and availability.

### Menu Management
- Browse restaurant menus.
- View dish prices, dietary types, and preparation times.
- Filter dishes by restaurant and available attributes.

### Shopping Cart
- Add dishes to cart.
- View cart items and quantities.
- Calculate total cart price.
- Remove items from cart.

### Order Management
- Place orders through the REST API.
- View order details.
- Track order status.
- Cancel eligible orders.
- Advance order status through the order lifecycle.

### MCP Integration
The project implements eight MCP tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

MCP uses Streamable HTTP transport.

## 🏗️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT, Argon2 password hashing |
| MCP | Model Context Protocol Python SDK |
| API Testing | Swagger UI, Pytest |
| Deployment | Render |
| Version Control | Git, GitHub |

## 📁 Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── routes/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   └── mcp_server.py
│
├── frontend/
│   └── index.html
│
├── data/
│   ├── restaurants.csv
│   ├── restaurants.json
│   ├── dishes.csv
│   ├── dishes.json
│   └── intents.json
│
├── tests/
│   ├── test_api.py
│   └── test_evaluation.py
│
├── docs/
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
└── .gitignore
```

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/malinibathala-debug/twiggy-genie.git
cd twiggy-genie
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Set a secure `SECRET_KEY` before running the application.

### 5. Run the backend

```bash
uvicorn backend.main:app --reload --port 8001
```

### 6. Open API documentation

Visit:

http://127.0.0.1:8001/docs

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| SECRET_KEY | Secret key used for JWT authentication |

Never commit real credentials, tokens, or secret keys.

## 🧪 Testing

Run the test suite:

```bash
pytest -v
```

Current automated tests cover:
- API health check.
- Home endpoint.
- Restaurant API.
- City-based restaurant search.
- Dish API.
- Evaluation token generation.
- Intent dataset structure and validation.

The supplied evaluation dataset contains 40 sample intents.

## 👤 Test Access

No permanent demo credentials are published.

An evaluation token can be generated through:

`POST /api/eval/token`

Example request:

```json
{
  "diet": "veg",
  "allergens": [],
  "city": "Hyderabad",
  "budget": 500
}
```

Use the returned JWT as a Bearer token when accessing authenticated endpoints.

## 📊 Dataset

The project includes:
- 120 restaurants across six Indian cities.
- 3,000 dishes.
- 40 sample evaluation intents.

Supported cities:
- Bengaluru
- Mumbai
- Delhi
- Hyderabad
- Chennai
- Pune

## 🤖 AI Usage Log

AI tools were used as development assistants for:
- Understanding the project requirements.
- Exploring MCP architecture and integration.
- Debugging and improving backend code.
- Frontend development support.
- Test planning and documentation.

The project implementation, testing, and final decisions were reviewed by the developer.

## ⚠️ Current Limitations

- The frontend currently uses basic keyword-based request handling rather than a fully integrated LLM agent.
- MCP remote connectivity requires final verification.
- Some dietary filtering and order-confirmation flows require further validation.
- SQLite storage on the free deployment environment may not persist across restarts.

## 👩‍💻 Developer

**Twiggy Genie — AI Engineer | Build**

GitHub: https://github.com/malinibathala-debug

---

*Built as part of the India AI Open AI Engineer Build Challenge — Round 2.*
