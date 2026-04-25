# Secure Distributed Ticket System

المشروع ده نسخة مظبوطة من نظام Distributed Ticket System علشان يطابق متطلبات التاسك: Nginx كـ HTTPS Gateway وLoad Balancer وRate Limiter، 3 API instances، JWT Authentication، RabbitMQ للـ async processing، Worker، وPostgreSQL للـ audit logs وrequest state tracking.

## Architecture

```text
Client
  ↓
Nginx HTTPS Gateway + Load Balancer + Rate Limit
  ↓
api1 / api2 / api3
  ↓
RabbitMQ Queue: support_tickets
  ↓
Worker
  ↓
PostgreSQL: tickets + audit_logs + request_states
```

## أهم التعديلات التي اتعملت

- تحويل `requirements.txt` من UTF-16 إلى UTF-8 علشان `pip install -r requirements.txt` يشتغل طبيعي.
- إضافة `Dockerfile` بدل ما كل container يعمل install كل مرة بطريقة عشوائية.
- إضافة healthchecks لـ PostgreSQL وRabbitMQ في `docker-compose.yml`.
- إضافة schema كامل لـ:
  - `tickets`
  - `audit_logs`
  - `request_states`
- إضافة كل states المطلوبة في التاسك:
  - `RECEIVED`
  - `AUTHENTICATED`
  - `QUEUED`
  - `CONSUMED`
  - `PROCESSED`
  - `FAILED`
- إضافة `source` و`service_name` في audit logs.
- جعل نفس `request_id` يمشي من API إلى RabbitMQ إلى Worker.
- إضافة HMAC signature بين API وWorker للتحقق من service identity.
- إضافة endpoint باسم `/task` بجانب `/tickets/` علشان يبقى مطابق لفكرة التاسك.
- إضافة `nginx/nginx-http.conf` لاستخدامه في تجربة Wireshark HTTP MITM.
- إضافة headers مفيدة:
  - `X-API-Instance`
  - `X-Request-ID`

## تشغيل المشروع من الصفر

مهم جدًا: علشان الـ schema اتغير، شغّل `down -v` أول مرة.

```bash
docker compose down -v --remove-orphans
docker compose up --build
```

اتأكد إن الكونتينرز شغالة:

```bash
docker ps
```

المفروض تلاقي:

```text
ticket_postgres
ticket_rabbitmq
ticket_api1
ticket_api2
ticket_api3
ticket_nginx
ticket_worker
```

## اختبار HTTPS والـ Load Balancing

```bash
curl -k -i https://localhost/health
```

لازم تشوف `200 OK` وheader اسمه `X-API-Instance` بقيمة `api1` أو `api2` أو `api3`.

Linux/macOS:

```bash
for i in {1..15}; do curl -k -s -i https://localhost/health | grep -i "x-api-instance"; done
```

PowerShell:

```powershell
for ($i=1; $i -le 15; $i++) { curl.exe -k -i https://localhost/health | findstr /I "x-api-instance" }
```

## اختبار HTTP redirect إلى HTTPS

```bash
curl -I http://localhost/health
```

المفروض يرجع `301` ومكان التحويل يكون `https://localhost/health`.

## تسجيل الدخول والحصول على JWT

Linux/macOS:

```bash
TOKEN=$(curl -k -s https://localhost/login/menna | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
echo $TOKEN
```

PowerShell:

```powershell
$token = (curl.exe -k -s https://localhost/login/menna | ConvertFrom-Json).access_token
$token
```

## اختبار unauthorized request

بدون token:

```bash
curl -k -i -X POST https://localhost/task \
  -H "Content-Type: application/json" \
  -d '{"requester_name":"Menna","requester_email":"menna@example.com","title":"Cannot login","description":"Login page fails","category":"technical"}'
```

المفروض يرجع `401 Unauthorized` ويتسجل state باسم `FAILED`.

## إرسال request طبيعي

Linux/macOS:

```bash
curl -k -i -X POST https://localhost/task \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"requester_name":"Menna","requester_email":"menna@example.com","title":"Cannot login","description":"Login page fails","category":"technical"}'
```

PowerShell:

```powershell
$body = @{
  requester_name = "Menna"
  requester_email = "menna@example.com"
  title = "Cannot login"
  description = "Login page fails"
  category = "technical"
} | ConvertTo-Json

curl.exe -k -i -X POST https://localhost/task `
  -H "Content-Type: application/json" `
  -H "Authorization: Bearer $token" `
  -d $body
```

الرد المفروض يحتوي على:

- `request_id`
- `api_instance`
- ticket data
- header `X-API-Instance`

بعد ثواني، الـ Worker هيحوّل ticket status من `queued` إلى `completed`.

## اختبار RabbitMQ

افتح:

```text
http://localhost:15672
```

Login:

```text
username: guest
password: guest
```

هتلاقي queue اسمها:

```text
support_tickets
```

## اختبار Database Logs

عرض tickets:

```bash
docker exec -it ticket_postgres psql -U postgres -d support_system -c "SELECT id, request_id, title, status, priority, assigned_team FROM tickets ORDER BY id;"
```

عرض state tracking:

```bash
docker exec -it ticket_postgres psql -U postgres -d support_system -c "SELECT request_id, state, service_name, status, source, timestamp FROM request_states ORDER BY id;"
```

عرض audit logs:

```bash
docker exec -it ticket_postgres psql -U postgres -d support_system -c "SELECT request_id, service_name, action, status, source, timestamp FROM audit_logs ORDER BY id;"
```

الفلو الطبيعي للـ request الواحد يكون تقريبًا:

```text
RECEIVED → AUTHENTICATED → QUEUED → CONSUMED → PROCESSED
```

وفي حالة الخطأ يظهر:

```text
FAILED
```

## اختبار Rate Limiting

Linux/macOS:

```bash
for i in {1..40}; do curl -k -s -o /dev/null -w "%{http_code}\n" https://localhost/health; done
```

PowerShell:

```powershell
for ($i=1; $i -le 40; $i++) { curl.exe -k -s -o NUL -w "%{http_code}`n" https://localhost/health }
```

المفروض تشوف `200` وبعدها `429` عند الضغط العالي.

## تجربة Wireshark MITM

### 1) HTTP mode

بدّل Nginx إلى HTTP فقط:

```bash
cp nginx/nginx.conf nginx/nginx-https.backup.conf
cp nginx/nginx-http.conf nginx/nginx.conf
docker compose restart nginx
```

ابعت request على HTTP:

```bash
curl -i http://localhost/health
```

وفي Wireshark استخدم filter:

```text
tcp.port == 80
```

مع أي request فيه JWT هتقدر تشوف headers والـ payload والـ token كنص واضح.

### 2) HTTPS mode

رجّع HTTPS:

```bash
cp nginx/nginx-https.backup.conf nginx/nginx.conf
docker compose restart nginx
```

ابعت request على HTTPS:

```bash
curl -k -i https://localhost/health
```

وفي Wireshark استخدم filter:

```text
tcp.port == 443
```

هتشوف encrypted packets، ومش هتلاقي payload أو JWT واضحين.

## Endpoints مهمة

```text
GET  /health
GET  /login/{name}
POST /task
POST /tickets/
GET  /tickets/
GET  /tickets/{ticket_id}
GET  /tickets/observability/audit-logs
GET  /tickets/observability/states
```

ملحوظة: كل endpoints تحت `/tickets` و`/task` محتاجة JWT في header:

```text
Authorization: Bearer <token>
```
