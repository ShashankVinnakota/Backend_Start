# Backend Journey — Day 2 Notes
**22 March 2026 · Week 1 · HTTP Fundamentals**

> 5 concepts · 10 quiz questions answered · 11 status codes learned · 3 real API calls made

---

## Table of Contents
1. [What happens when you type a URL](#1-what-happens-when-you-type-a-url)
2. [HTTP Methods](#2-http-methods)
3. [HTTP Status Codes](#3-http-status-codes)
4. [Anatomy of HTTP Requests and Responses](#4-anatomy-of-http-requests-and-responses)
5. [JSON — the language of APIs](#5-json--the-language-of-apis)
6. [Postman — making real API calls](#6-postman--making-real-api-calls)
7. [Common Mistakes and Misconceptions](#7-common-mistakes-and-misconceptions)
8. [Quick Reference Cheat Sheet](#8-quick-reference-cheat-sheet)
9. [Day 3 Preview](#9-day-3-preview)

---

## 1. What Happens When You Type a URL

When you type `https://api.github.com/users/alice` and press Enter, 8 distinct steps happen across multiple computers, protocols, and layers.

### Step 1 — Cache check

Before hitting the network, your computer checks three places in order:

1. **Browser cache** — did I visit this URL recently?
2. **OS DNS cache** — has this computer resolved this domain before?
3. **`/etc/hosts` file** — is there a manual override for this domain?

If any of these have the answer, it skips straight to Step 4. This is why a site loads instantly after you visited it, and slowly the first time.

### Step 2 — DNS resolution

Your computer knows how to find `142.250.195.46` (a number). It doesn't know how to find `api.github.com` (a name). DNS is the phone book that converts one to the other.

```
Your computer → asks your Router
Router        → asks your ISP's DNS server
ISP DNS       → asks a Root DNS server ("who handles .com?")
Root DNS      → points to .com nameserver
.com NS       → points to github.com's nameserver
github.com NS → returns the IP: 140.82.121.6
```

This takes 20–120ms and happens invisibly. The result gets cached so it doesn't repeat for the same domain.

> **Key insight:** Domain names are for humans. IP addresses are for computers. DNS is the translator between the two worlds.

### Step 3 — TCP handshake

Now your computer has the IP address. It needs to open a reliable connection before sending anything. TCP handshake — three messages:

```
Your computer  →  "SYN"       →  Server
Your computer  ←  "SYN-ACK"   ←  Server
Your computer  →  "ACK"        →  Server
```

- **SYN** = "I want to connect, here's my sequence number"
- **SYN-ACK** = "OK, I accept, here's mine"
- **ACK** = "Got it, connection established"

After these three messages, a reliable channel exists. TCP guarantees delivery and order — neither side will lose packets.

### Step 4 — TLS handshake (HTTPS only)

Because the URL starts with `https://`, there's an additional security handshake before any data is sent.

```
Your computer  →  "Hello, I support these encryption methods"
Server         ←  "Here's my SSL certificate, use this key"
Your computer  →  verifies certificate is legitimate
Both sides        agree on an encryption key
```

After this, everything is encrypted. Your ISP cannot read it. Nobody on the same WiFi can read it.

> **For your backend:** When you deploy FastAPI, Nginx handles TLS for you. Your Python code receives already-decrypted requests — you never touch the encryption layer.

### Step 5 — HTTP request sent

The actual request travels as a formatted text document:

```
GET /users/alice HTTP/1.1
Host: api.github.com
Accept: application/json
Authorization: Bearer ghp_xxxxxxxxxxxx
```

### Step 6 — Server processes the request

```
Nginx (reverse proxy)  →  receives raw request
                       →  decrypts TLS
                       →  routes to correct backend service
Backend app            →  parses URL: /users/alice
                       →  checks auth: is the token valid?
                       →  queries database
                       →  serializes result to JSON
Nginx                  →  sends response back
```

**Your FastAPI code lives here** — in the "Backend app" step. Everything else is infrastructure.

### Step 7 — HTTP response travels back

```
HTTP/1.1 200 OK
Content-Type: application/json
X-RateLimit-Remaining: 58

{
  "login": "alice",
  "id": 1234567,
  "name": "Alice Smith"
}
```

### Step 8 — Client uses the response

Reads the status code → decides what to do → parses the body → displays data. The status code is instructions to the client. 200 means success, 404 means show an error, 401 means ask the user to log in.

### The one thing to remember

**Step 6 is your entire job as a backend developer.** Everything else — DNS, TCP, TLS, Nginx — is infrastructure. You write the bit that receives a parsed request, does something with it, and returns a response.

### DNS vs TCP — the key distinction

| | DNS | TCP |
|--|-----|-----|
| Solves | A naming problem | A reliability problem |
| What it does | Translates domain names to IP addresses | Guarantees data arrives complete and in order |
| When it runs | Before any connection exists | After DNS resolves the address |
| Think of it as | The phone book | The phone call itself |

---

## 2. HTTP Methods

HTTP methods are the **verbs** of the web. The URL is the noun (what resource). The method is the verb (what action).

```
GET    /users/1       →  give me user 1
POST   /users         →  create a new user
PUT    /users/1       →  replace user 1 entirely
PATCH  /users/1       →  update part of user 1
DELETE /users/1       →  remove user 1
```

### GET — read data

GET retrieves data. Two strict rules:

1. **No side effects** — must not change anything on the server. Idempotent and safe.
2. **No body** — data goes in the URL as query parameters, never in a body.

```
GET /products                              → all products
GET /products/42                           → one product
GET /products?category=electronics         → filtered list
```

### POST — create something new

POST creates a new resource. Data travels in the **request body** as JSON.

```
POST /users
Body: {"name": "Alice", "email": "alice@gmail.com", "role": "admin"}
→ 201 Created
Body: {"id": 7, "name": "Alice", "email": "alice@gmail.com", "created_at": "..."}
```

POST is **not idempotent** — calling it twice creates two users. The server assigns the id. Always return `201 Created` (not 200) and include the created resource in the response body.

### PUT — replace entirely

PUT replaces a resource completely. You must send every field — missing fields get wiped.

```
PUT /users/7
Body: {"name": "Alice Smith", "email": "alice@gmail.com", "role": "admin"}
→ 200 OK
```

PUT is **idempotent** — sending the same PUT twice produces the same result.

> **Warning:** If you send `PUT /users/7 {"name": "Alice Smith"}` — email and role are gone. Never use PUT for partial updates.

### PATCH — update partially

PATCH updates only the fields you send. Everything else stays untouched.

```
PATCH /users/7
Body: {"email": "new@gmail.com"}
→ 200 OK  (only email changed, name and role untouched)
```

Use `Optional` fields in Pydantic — only update what's provided. In practice, most APIs use PATCH for updates.

### DELETE — remove a resource

DELETE removes the resource. No request body needed. Returns `204 No Content` on success.

```
DELETE /users/7  →  204 No Content  (success, nothing to return)
DELETE /users/7  →  404 Not Found   (already deleted — still idempotent)
```

### PUT vs PATCH — the interview question

| | PUT | PATCH |
|--|-----|-------|
| What you send | The full resource | Only changed fields |
| Missing fields | Wiped / reset to null | Left unchanged |
| Use when | Replacing entirely | Partial update (most common) |
| Idempotent? | Yes | Usually yes |

**Concrete example:**
```
Current: {"name": "Alice", "email": "alice@gmail.com", "role": "admin"}

PUT  /users/7 {"name": "Alice Smith"}
→ {"name": "Alice Smith", "email": null, "role": null}   ← email + role GONE

PATCH /users/7 {"name": "Alice Smith"}
→ {"name": "Alice Smith", "email": "alice@gmail.com", "role": "admin"}  ← only name changed
```

### Idempotency — what it means and why it matters

Idempotent means: calling it multiple times has the same effect as calling it once.

| Method | Idempotent? | Why |
|--------|------------|-----|
| GET | Yes | Just reads, never changes |
| POST | No | Each call creates a new resource |
| PUT | Yes | Same data = same result |
| PATCH | Usually | Same update = same result |
| DELETE | Yes | Resource is gone either way |

**Why it matters:** Networks are unreliable. If a request times out, should you retry it? If it's idempotent — yes, safely. If it's POST — dangerous, you might create duplicates.

### API design rule — method is the action, URL is the resource

```
✅  DELETE /users/7          ← method says what, URL says which resource
❌  POST /users/delete/7     ← verb in the URL — the method's job
❌  GET /getUserById?id=7    ← action in the URL, not a resource
```

---

## 3. HTTP Status Codes

Status codes are how your server communicates success and failure. Every response has one.

### The numbering pattern — memorise this

| Range | Meaning | Who's at fault |
|-------|---------|---------------|
| 1xx | Hold on, still working | — |
| 2xx | Here you go — success | — |
| 3xx | It moved, go here instead | — |
| 4xx | You did something wrong | Client's fault |
| 5xx | I did something wrong | Your fault (server) |

> **Most important rule:** 4xx = client's fault. 5xx = your fault. As a backend developer, 5xx errors are your problem to fix.

### 2xx — Success

| Code | Name | When to use |
|------|------|-------------|
| 200 | OK | GET, PUT, PATCH succeeded. Has a response body. |
| 201 | Created | POST succeeded. New resource created. Body contains new object with id. |
| 204 | No Content | DELETE succeeded. Nothing to return. Body must be empty. |

> Never return `{"message": "deleted"}` with a 204 — the 204 already communicates success.

### 3xx — Redirects

| Code | Name | When to use |
|------|------|-------------|
| 301 | Moved Permanently | Resource lives at new URL forever. Update your links. |
| 302 | Found (Temporary) | Resource temporarily elsewhere. Come back here next time. |

### 4xx — Client errors

| Code | Name | When to use |
|------|------|-------------|
| 400 | Bad Request | Malformed request — missing fields, wrong format, your business logic rejects it |
| 401 | Unauthorized | Not authenticated — no token, expired token, invalid token |
| 403 | Forbidden | Authenticated but not authorised — valid token, wrong permissions |
| 404 | Not Found | Resource doesn't exist at this URL |
| 422 | Unprocessable Entity | FastAPI auto-returns this when Pydantic type validation fails |
| 429 | Too Many Requests | Rate limit hit — client sending too fast |

### 5xx — Server errors

| Code | Name | When to use |
|------|------|-------------|
| 500 | Internal Server Error | Unhandled exception in your code — FastAPI catches these automatically |
| 503 | Service Unavailable | Server up but can't handle requests — DB down, overloaded |

### 401 vs 403 — the most confused codes

```
401 Unauthorized  =  "I don't know who you are"
                      No token / expired token / invalid token
                      Fix: log in and get a valid token

403 Forbidden     =  "I know who you are, but you can't do this"
                      Valid token, wrong role / permissions
                      Fix: you need elevated permissions — logging in again won't help
```

**Real scenarios:**
```
GET /dashboard (no Authorization header)      → 401
GET /dashboard (expired token)                → 401
DELETE /admin/users/1 (valid token, not admin) → 403
GET /users/999 (user doesn't exist)            → 404
```

### How to pick the right status code

```
Did the request succeed?
  → Yes:
      Created something new?   → 201
      Has data to return?      → 200
      Nothing to return?       → 204

  → No — client did something wrong?
      Bad data / missing fields?          → 400 or 422
      Not logged in / no valid token?     → 401
      Logged in but no permission?        → 403
      Resource doesn't exist?             → 404
      Too many requests?                  → 429

  → No — YOUR server did something wrong?
      Unhandled crash / bug?              → 500
      DB down / overloaded?               → 503
```

### 400 vs 422 — when to use which

| | 400 Bad Request | 422 Unprocessable Entity |
|--|-----------------|--------------------------|
| Who returns it | You, manually | FastAPI/Pydantic, automatically |
| When | Business logic fails — "username already taken" | Type validation fails — name is int instead of str |
| JSON validity | May be invalid JSON | JSON is valid, content is wrong |

---

## 4. Anatomy of HTTP Requests and Responses

Every HTTP request and response is a formatted text document with exactly three parts.

### HTTP Request — three parts

```
POST /users HTTP/1.1                        ← Part 1: Request line
Host: api.github.com                        ← Part 2: Headers (start)
Content-Type: application/json
Authorization: Bearer ghp_xxxxxxxxxxxx
Accept: application/json
                                            ← Blank line (mandatory separator)
{                                           ← Part 3: Body
    "name": "Alice",
    "email": "alice@gmail.com"
}
```

**Part 1 — Request line:**
- Method — what to do (`POST`)
- Path — which resource (`/users`)
- HTTP version — almost always `HTTP/1.1`

**Part 2 — Headers:**
Key-value pairs separated by colons. Each on its own line. The blank line after headers is mandatory — it signals "headers done, body starts."

**Part 3 — Body:**
The actual data. Only present on POST, PUT, PATCH. Never on GET or DELETE.

### HTTP Response — three parts

```
HTTP/1.1 201 Created                        ← Part 1: Status line
Content-Type: application/json              ← Part 2: Headers (start)
X-RateLimit-Remaining: 57
Cache-Control: no-cache
                                            ← Blank line (mandatory separator)
{                                           ← Part 3: Body
    "id": 7,
    "name": "Alice",
    "created_at": "2026-03-22T10:32:00Z"
}
```

**Part 1 — Status line:**
- HTTP version — `HTTP/1.1`
- Status code — `201`
- Reason phrase — `Created` (human readable, ignored by code)

**Part 2 — Response headers:**
Server tells the client about the response — format, caching rules, rate limits.

**Part 3 — Body:**
The actual data. Empty for 204 responses. Almost always JSON for APIs.

### Key headers — know these cold

| Header | Direction | What it does |
|--------|-----------|-------------|
| `Content-Type` | Both | Format of the body — `application/json` for APIs |
| `Authorization` | Request | Your identity — `Bearer <token>` for JWT auth |
| `Accept` | Request | What format you want back |
| `Host` | Request | Which domain — required in HTTP/1.1 |
| `Cache-Control` | Response | Can this be cached and for how long |
| `Set-Cookie` | Response | Server wants to store a cookie in your browser |
| `X-RateLimit-*` | Response | How many requests you have left this window |

> Headers starting with `X-` are custom — not part of the HTTP standard, just conventions companies use.

---

## 5. JSON — the Language of APIs

JSON is a text format for representing structured data. Every modern API uses it. Your Python dict → FastAPI serializes it → JSON string in the response body. Incoming JSON → FastAPI deserializes it → Pydantic model. You never manually parse JSON.

### The six JSON value types

```json
{
    "name": "Alice",
    "age": 25,
    "score": 9.5,
    "is_admin": true,
    "tags": ["python", "backend"],
    "address": {
        "city": "Hyderabad",
        "country": "India"
    },
    "deleted_at": null
}
```

| Type | Example | Python equivalent |
|------|---------|------------------|
| String | `"Alice"` | `str` |
| Number | `25`, `9.5` | `int`, `float` |
| Boolean | `true`, `false` | `True`, `False` |
| Array | `["python", "backend"]` | `list` |
| Object | `{"city": "Hyderabad"}` | `dict` |
| Null | `null` | `None` |

> **Note:** JSON booleans are lowercase (`true`/`false`). Python booleans are capitalised (`True`/`False`). FastAPI handles conversion automatically.

---

## 6. Postman — Making Real API Calls

Postman is a GUI tool for making HTTP requests. Think of it as a browser for APIs — you control the method, headers, and body, and see the full raw response.

### Install

1. Go to https://postman.com/downloads
2. Download for your OS
3. Install and open — skip account creation

### The four parts of Postman you'll use every day

| Part | What it does |
|------|-------------|
| Method dropdown | Switch between GET, POST, PUT, PATCH, DELETE |
| URL bar | Paste your endpoint URL |
| Tabs (Headers, Body, Auth) | Add auth tokens, send JSON body on POST/PATCH |
| Response panel | Status code, response headers, full JSON body |

### What to read on every response

```
1. Status code        → did it work? which category?
2. Response time      → how fast did the server respond? (in ms)
3. Content-Type       → what format is the response?
4. Response body      → what did the server actually return?
```

### Three requests you made today — and what they proved

```
GET https://api.github.com/users/YOUR_USERNAME
→ 200 OK + JSON profile body
   Proved: valid GET returns 200 with data

GET https://api.github.com/users/xthisuserdoesnotexist99999xyz
→ 404 Not Found + {"message": "Not Found"}
   Proved: missing resource returns 404

GET https://api.github.com/user  (no auth header)
→ 401 Unauthorized + {"message": "Requires authentication"}
   Proved: protected route without token returns 401
```

### Reading response headers in Postman

Click the **Headers** tab on any response. You'll see the concepts from today live on a real API:

```
Content-Type          application/json; charset=utf-8
X-RateLimit-Limit     60
X-RateLimit-Remaining 57
Cache-Control         public, max-age=60
X-GitHub-Request-Id   A1B2:C3D4:E5F6
```

---

## 7. Common Mistakes and Misconceptions

| Mistake | Why it's wrong | The rule |
|---------|---------------|----------|
| Returning `200` for a POST | Tells the client nothing was created | Always return `201 Created` for successful POST |
| Returning `{"message":"deleted"}` with `204` | 204 means no body — they contradict | 204 = empty body, always |
| Using `401` when user has wrong role | User is authenticated, just not authorised | Valid token + wrong permissions = `403` |
| Using `403` when no token sent | User isn't authenticated at all | No token / invalid token = `401` |
| Putting actions in URLs | `POST /users/delete/7` mixes verb into noun | Method is the action: `DELETE /users/7` |
| Sending partial body with PUT | Missing fields get wiped silently | Use PATCH for partial updates |
| Assuming idempotent = no state change | DELETE changes state but is still idempotent | Idempotent = same result on repeat calls, not no change |

---

## 8. Quick Reference Cheat Sheet

### HTTP methods at a glance

```
GET    /resources          → 200 + list
GET    /resources/id       → 200 + object  (404 if not found)
POST   /resources          → 201 + new object
PUT    /resources/id       → 200 + replaced object
PATCH  /resources/id       → 200 + updated object
DELETE /resources/id       → 204 no body  (404 if not found)
```

### Status codes — the ones you'll use most

```
200  OK                    → successful GET, PUT, PATCH
201  Created               → successful POST
204  No Content            → successful DELETE
400  Bad Request           → your validation logic rejects it
401  Unauthorized          → not authenticated (no/bad token)
403  Forbidden             → authenticated but not authorised
404  Not Found             → resource doesn't exist
422  Unprocessable Entity  → Pydantic type validation failed (FastAPI auto)
429  Too Many Requests     → rate limit hit
500  Internal Server Error → unhandled exception in your code
503  Service Unavailable   → DB down / server overloaded
```

### HTTP request structure

```
METHOD /path HTTP/1.1      ← request line
Header-Name: value         ← headers (one per line)
Another-Header: value
                           ← blank line (mandatory)
{ "body": "json here" }    ← body (POST/PUT/PATCH only)
```

### HTTP response structure

```
HTTP/1.1 200 OK            ← status line
Header-Name: value         ← headers
Content-Type: application/json
                           ← blank line (mandatory)
{ "data": "json here" }    ← body (empty for 204)
```

### The URL journey — 8 steps

```
1. Cache check         → browser/OS/hosts file
2. DNS resolution      → domain name → IP address
3. TCP handshake       → SYN → SYN-ACK → ACK
4. TLS handshake       → encrypt the connection (HTTPS only)
5. HTTP request sent   → method + headers + body travel to server
6. Server processes    → YOUR FASTAPI CODE LIVES HERE
7. HTTP response sent  → status + headers + body travel back
8. Client uses it      → reads status code, parses body
```

### Key interview answers

**DNS vs TCP:**
DNS solves a naming problem — translates domain names to IP addresses. TCP solves a reliability problem — guarantees data arrives complete and in order. DNS runs before any connection. TCP is the connection.

**401 vs 403:**
401 = "I don't know who you are" — no token, expired token, invalid token. 403 = "I know who you are, but you can't do this" — valid token, wrong permissions.

**PUT vs PATCH:**
PUT replaces the entire resource — missing fields get wiped. PATCH updates only the fields you send — everything else untouched. Use PATCH for partial updates.

**What is idempotent:**
Calling it multiple times has the same effect as calling it once. GET, PUT, DELETE are idempotent. POST is not.

---

## 9. Day 3 Preview — REST Principles + URL Design

Day 3 is the last theory day before Week 2 moves into Git branching and tooling. After Day 3, you'll have everything you need to write your first FastAPI route in Week 3.

| Topic | What you'll learn |
|-------|------------------|
| **What REST actually is** | The six constraints — and what "RESTful" really means |
| **URL design** | Resources not actions, nouns not verbs |
| **Nested resources** | `/users/1/posts/5` — when and how to nest |
| **Path vs query params** | `/users/42` vs `/users?id=42` — when to use which |
| **Design a full API** | Design routes for a real product on paper before any code |

> **Day 3 checkpoint:** You should be able to look at any API URL and immediately say whether it's well-designed or not — and why.

---

*End of Day 2 Notes — Backend Journey*