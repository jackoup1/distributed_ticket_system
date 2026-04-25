# Short Report - Secure Distributed Ticket System

## 1. الفكرة العامة

المشروع عبارة عن distributed system لمعالجة support tickets. العميل يرسل request إلى Nginx، وNginx يوزع الطلبات على 3 API instances. الـ API يتحقق من JWT token، يولد request id، يسجل states في PostgreSQL، ثم يرسل task إلى RabbitMQ. الـ Worker يستهلك الرسالة، يتحقق من service identity، يعالج ticket، ويسجل باقي الـ states في قاعدة البيانات.

## 2. مكونات السيستم

- **Nginx**: reverse proxy، load balancer، rate limiter، HTTPS termination، وHTTP to HTTPS redirect.
- **API instances**: ثلاث نسخ `api1`, `api2`, `api3` لمعالجة الطلبات وإثبات load balancing.
- **JWT Authentication**: أي request على `/task` أو `/tickets` لازم يكون معه Bearer token.
- **RabbitMQ**: message broker لتخزين tasks وإرسالها إلى Worker.
- **Worker**: يستهلك الرسائل من RabbitMQ ويعالج tickets بشكل asynchronous.
- **PostgreSQL**: يخزن tickets، audit logs، وrequest states.

## 3. Request Tracking

كل request يحصل على `request_id` بصيغة UUID. نفس الـ `request_id` ينتقل من API إلى RabbitMQ إلى Worker. يتم تسجيل كل transition في جدول `request_states`.

States المستخدمة:

```text
RECEIVED, AUTHENTICATED, QUEUED, CONSUMED, PROCESSED, FAILED
```

## 4. Audit Logging

كل log entry يحتوي على:

- timestamp
- service_name
- request_id
- action
- status
- source
- payload/details

## 5. Security Mechanisms

- HTTPS في Nginx باستخدام self-signed certificate محلي.
- Redirect من HTTP إلى HTTPS.
- JWT authentication بين client وAPI.
- HMAC signature بين API وWorker للتحقق من service identity.
- Rate limiting في Nginx لمنع excessive requests.

## 6. HTTP vs HTTPS في Wireshark

في HTTP mode، يمكن رؤية request headers والـ JWT والـ payload بوضوح لأن الاتصال غير مشفر.

في HTTPS mode، تظهر packets مشفرة، ولا يظهر الـ JWT أو payload كنص واضح، لأن TLS يحمي البيانات أثناء النقل.

## 7. أهم أوامر الاختبار

```bash
docker compose down -v --remove-orphans
docker compose up --build
curl -k -i https://localhost/health
curl -I http://localhost/health
```

تسجيل الدخول:

```bash
curl -k https://localhost/login/menna
```

إرسال task:

```bash
curl -k -X POST https://localhost/task \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"requester_name":"Menna","requester_email":"menna@example.com","title":"Cannot login","description":"Login page fails","category":"technical"}'
```
