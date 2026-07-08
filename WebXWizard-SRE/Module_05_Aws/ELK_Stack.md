# DevOps Tools: The ELK Stack (Elasticsearch, Logstash, Kibana & OpenSearch)

This module covers the ELK stack (Elasticsearch, Logstash, Kibana) and its cloud-managed version (Amazon OpenSearch Service), focusing on log ingestion pipelines, Grok parsing, index management, and SRE log analytics.

---

## STEP 1: THEORY

### 1. What is the ELK Stack?
The ELK Stack is a collection of three open-source tools:
- **Elasticsearch**: A search and analytics engine where logs are stored and indexed.
- **Logstash**: A server-side data processing pipeline that ingests data from multiple sources simultaneously, transforms it, and then sends it to Elasticsearch.
- **Kibana**: A visualization tool that lets users visualize data with charts and graphs in Elasticsearch and manage indices.
- *Note*: **Filebeat** is often added as a lightweight agent installed on edge servers to ship logs to Logstash/Elasticsearch (forming the "EFK" or "B.E.L.K" stack).

### 2. Why Was It Created?
Before centralized logging, if a user reported a checkout error, a DevOps engineer had to SSH into each of the 10 web servers, locate the log files (e.g. `/var/log/nginx/error.log`), and manually search using command-line tools like `grep`, `tail`, and `awk`. This was slow, insecure, and impossible to scale as server counts grew to hundreds of nodes.

### 3. What Problem Does It Solve?
ELK solves the problem of decentralized and unstructured logs. It aggregates all logs (application, database, operating system, network) into a single, searchable repository, allowing near real-time querying, dashboard creation, and proactive alerting.

### 4. Real-World Example
An application crashes during an overnight deployment. The on-call SRE opens Kibana, filters for logs with level `ERROR` in the last 15 minutes, identifies a `NullPointerException` stack trace, and rolls back the deployment immediately.

### 5. Interview Explanation
> *"The ELK Stack is a centralized logging and observability platform. Filebeat runs on servers as a daemon to collect and ship raw log files. Logstash acts as the ETL (Extract, Transform, Load) processor, using inputs, filters (like Grok parser), and outputs to structure logs into JSON. Elasticsearch acts as the high-performance document store indexing the logs, and Kibana provides the web interface to query and visualize the logs."*

---

## STEP 2: ARCHITECTURE

Here is the log ingestion and query lifecycle architecture:

```text
  EDGE WEB SERVERS                    CENTRAL MONITORING ENVIRONMENT
  +-----------------------+
  |  [ Nginx Server ]     |
  |  * Filebeat Agent     | ──(Raw log streams)──┐
  +-----------------------+                       ▼
  +-----------------------+              +------------------+
  |  [ Application API ]  | ──(Raw logs)──> [ Logstash Engine ]
  |  * Filebeat Agent     |              |  * Grok Parser   |
  +-----------------------+              +--------┬---------+
                                                  │
                                                  ▼ (Structured JSON)
                                         +------------------+
                                         |  Elasticsearch   | (Store & Search Index)
                                         |  Cluster         |
                                         +--------┬---------+
                                                  │
                                                  ▼ (REST Query)
                                         +------------------+
                                         |  Kibana Web UI   | <── [ SRE Engineer ]
                                         +------------------+
```

---

## STEP 3: HANDS-ON LAB

### 1. Run a Local ELK Stack via Docker Compose

#### 1. Write the `docker-compose.yml` file:
Save the following file in a directory as `docker-compose.yml`:
```yaml
version: '7.8'
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.17.10
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - bootstrap.memory_lock=true
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    ulimits:
      memlock:
        soft: -1
        hard: -1
    ports:
      - "9200:9200"

  kibana:
    image: docker.elastic.co/kibana/kibana:7.17.10
    container_name: kibana
    ports:
      - "5601:5601"
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    depends_on:
      - elasticsearch
```

#### 2. Start the ELK Stack:
```bash
docker-compose up -d
```

#### 3. Verify Elasticsearch Engine REST API:
```bash
curl -X GET http://localhost:9200/
```
You should receive a JSON response containing:
`"tagline" : "You Know, for Search"`

#### 4. Create and Query a Log Index in Elasticsearch:
```bash
# Insert a log document
curl -X POST "http://localhost:9200/app-logs/_doc/1?pretty" \
  -H 'Content-Type: application/json' \
  -d'
  {
    "timestamp": "2026-06-24T12:00:00Z",
    "level": "ERROR",
    "service": "payment-api",
    "message": "Transaction failed for user 90444: Timeout"
  }'

# Search for the log document
curl -X GET "http://localhost:9200/app-logs/_search?q=payment-api&pretty"
```

---

## STEP 4: DEEP DIVE

### 1. Logstash Pipeline Syntax
Logstash configurations are structured into three blocks:
- **Input**: Defines where to listen (e.g. file, beats, syslogs, TCP port).
- **Filter**: Structures, parses, and cleans the logs. The **Grok** plugin uses regular expression patterns to name raw fields (e.g. converting a raw string line into database fields).
- **Output**: Defines where to send the structured logs (usually Elasticsearch).

Example of a basic pipeline:
```text
input {
  beats {
    port => 5044
  }
}
filter {
  grok {
    match => { "message" => "%{IPORHOST:clientip} %{USER:ident} %{USER:auth} \[%{HTTPDATE:timestamp}\] \"%{WORD:verb} %{URIPATHPARAM:request} HTTP/%{NUMBER:httpversion}\" %{NUMBER:response}" }
  }
}
output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "nginx-access-%{+YYYY.MM.dd}"
  }
}
```

### 2. Elasticsearch Index Management & Sharding
- **Shard**: Elasticsearch splits a large search index into pieces called **shards**, distributing them across multiple nodes to run queries in parallel.
- **Index Lifecycle Management (ILM)**: Automates log cleanups. Because logs grow infinitely, you configure ILM policies to move indices from fast SSDs (**Hot tier**) to slow HDD storage (**Warm tier**) after 7 days, delete query indexes after 30 days, or archive to S3.

---

## STEP 5: TROUBLESHOOTING

### 1. Elasticsearch Status RED
- **Problem**: Querying Elasticsearch returns `cluster status red` or Kibana shows `Elasticsearch is unhealthy`.
- **Cause**: One or more primary shards are unassigned due to disk capacity warnings. If host disk space exceeds **95%** (flood stage watermark), Elasticsearch blocks all database write operations and sets the cluster status to RED.
- **Fix**: Free up disk space or increase host storage. Run this API request to unblock writing:
```bash
curl -X PUT "http://localhost:9200/_cluster/settings?pretty" \
  -H 'Content-Type: application/json' \
  -d'{"transient": {"cluster.blocks.read_only_allow_delete": null}}'
```

### 2. Kibana Connection Error: `Unable to connect to Elasticsearch`
- **Problem**: Kibana displays a loading error stating it cannot find Elasticsearch.
- **Cause**: Network routing mismatch or host configuration.
- **Fix**: Check `kibana.yml`. Ensure `elasticsearch.hosts` is pointing to the correct address. If running in Docker, ensure both containers are on the same virtual docker network and use `http://elasticsearch:9200`.

---

## STEP 6: INTERVIEW QUESTIONS

### 1. Beginner Questions
- **Q**: What is the default port for Elasticsearch and Kibana?
  - **A**: Elasticsearch default port is `9200` (REST API). Kibana default port is `5601` (Web Dashboard).
- **Q**: Why do we use Filebeat instead of just running Logstash on every server?
  - **A**: Logstash runs on Java Virtual Machine (JVM) and consumes high memory/CPU (256MB+). Filebeat is a lightweight agent written in Go, requiring less than 20MB of RAM, making it safe to run on application servers.

### 2. Intermediate Questions
- **Q**: What is a Grok filter in Logstash?
  - **A**: A built-in regex parser tool inside Logstash that parses unstructured text logs (like syslogs or Apache logs) into structured, queryable JSON fields.
- **Q**: What is a Primary Shard and a Replica Shard?
  - **A**: A Primary Shard is the writeable division of an index. A Replica Shard is a read-only copy of the primary shard stored on a different node to ensure data durability and query failover.

### 3. Advanced Questions
- **Q**: How would you resolve a Logstash ingestion bottleneck where logs are piling up on servers?
  - **A**: 1. Deploy a queue (like Apache Kafka or AWS Kinesis) between Filebeat and Logstash to buffer the spike. 2. Scale out Logstash instances horizontally. 3. Adjust the `pipeline.workers` setting in `logstash.yml` to utilize more CPU cores.
- **Q**: Explain the difference between Elasticsearch index mapping types `keyword` and `text`.
  - **A**: `keyword` fields are stored exactly as-is and are not analyzed; they are used for exact matches, filtering, and aggregations (e.g. `status_code: 500`). `text` fields are analyzed, tokenized, and split into individual words for full-text search.

### 4. Scenario-Based Questions
- **Q**: *"Our Kibana search queries have become extremely slow in the last week. SREs are complaining logs take minutes to load. How do you troubleshoot this?"*
  - **A**: 1. Check Elasticsearch node CPU/Memory usage. 2. Verify shard sizes; ideal shard sizes should be between 10GB and 50GB (too many small shards cause high metadata overhead). 3. Implement an Index Lifecycle Policy (ILM) to merge and shrink old indices, closing indices older than 30 days.

---

## STEP 7: REAL COMPANY USE CASES

### 1. Adobe (Observability and Scaling)
Adobe runs large-scale Elasticsearch clusters to process logs from its Creative Cloud APIs. By centralizing logs via ELK, their SRE teams parse millions of operations per second, instantly catching application errors before they impact global desktop synchronization.

---

## STEP 8: PROJECT

Let's write a pipeline check shell script that tests Logstash config formatting and validates Elasticsearch ingestion:

```bash
#!/bin/bash
# check_elk.sh - Validate ELK stack connection and verify index creation

ES_HOST="http://localhost:9200"

echo "Checking Elasticsearch health..."
HEALTH_RESP=$(curl -s "$ES_HOST/_cluster/health")

if [[ $? -ne 0 ]]; then
  echo "ERROR: Elasticsearch is unreachable on $ES_HOST"
  exit 1
fi

STATUS=$(echo "$HEALTH_RESP" | grep -oP '"status":"\K[^"]+')
echo "Elasticsearch Status: $STATUS"

if [[ "$STATUS" == "red" ]]; then
  echo "WARNING: Cluster is RED. Searching for unassigned shards..."
  curl -s "$ES_HOST/_cat/shards?v" | grep UNASSIGNED
else
  echo "Cluster is healthy ($STATUS)."
fi
```

---

## STEP 9: ASSIGNMENT

### Practice Tasks (5)
1. Start Elasticsearch and Kibana using Docker.
2. Index 3 test application log documents.
3. Query Elasticsearch documents using query string format via CLI.
4. Set up an index pattern in Kibana.
5. Create a dashboard displaying a bar chart of error counts.

### Debugging Tasks (5)
1. **Scenario**: Elasticsearch container crashes on launch with `max virtual memory areas vm.max_map_count [65530] is too low`. *Fix*: Set host configuration via `sudo sysctl -w vm.max_map_count=262144`.
2. **Scenario**: Filebeat cannot connect to Logstash: `connection refused`. *Fix*: Check that Logstash has the `beats` input plugin listening on port `5044`.
3. **Scenario**: Logs in Kibana display the error `Grok Parse Failure`. *Fix*: Test your Grok regex expression using the Kibana Grok Debugger tool to align the fields.
4. **Scenario**: Kibana fails with `Request Timeout after 30000ms`. *Fix*: Increase JVM heap memory size for Elasticsearch in `ES_JAVA_OPTS` to optimize search limits.
5. **Scenario**: A query in Kibana does not return logs from yesterday. *Fix*: Adjust the Kibana time filter window in the top-right corner to include historical data ranges.

---

## STEP 10: REVISION NOTES

### Elasticsearch REST API commands
- `GET /_cluster/health`: Check cluster status (Green/Yellow/Red).
- `GET /_cat/indices?v`: List all storage indices.
- `DELETE /<index-name>`: Delete index and free up disk storage space.
- `POST /<index>/_search`: Search documents using JSON Query DSL.
