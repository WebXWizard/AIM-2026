# 📄 YAML Fundamentals & Short Notes

## 1. What is YAML?
**YAML** = YAML Ain't Markup Language

YAML is a human-readable data serialization language used to store and exchange data.

**Key Points:**
* Data serialization format
* Similar to JSON and XML
* Stores only data, not executable commands
* Commonly used for configuration files
* Widely used in DevOps

**Examples:**
```yaml
name: Shahe Alam
role: DevOps Engineer
```
Equivalent JSON:
```json
{
  "name": "Shahe Alam",
  "role": "DevOps Engineer"
}
```

---

## 2. Data Serialization
Serialization means converting an object into a stream of bytes so it can be:
* Stored in memory
* Stored in a database
* Transmitted over a network
* Written into files

**Flow:**
`Object` ➔ `Serializer` ➔ `Byte Stream` ➔ `YAML / JSON / XML` ➔ `Storage / Network`

**Deserialization:**
`YAML / JSON / XML` ➔ `Deserializer` ➔ `Object`

---

## 3. Where YAML is Used?
**DevOps:**
* Docker Compose
* Kubernetes
* Ansible
* GitHub Actions
* GitLab CI/CD
* ArgoCD
* Helm Charts

**Other Uses:**
* Configuration Files
* Logging
* Caching
* Data Exchange

---

## 4. Benefits of YAML
* **Easy to Read:**
  ```yaml
  name: Shahe
  age: 22
  ```
* **Strict Syntax:** Indentation matters.
  ```yaml
  person:
    name: Shahe
    age: 22
  ```
* **Easily Convertible:** Can be converted to JSON, XML
* **Supports Complex Data Structures:** Lists, Maps, Nested Objects
* **Easy Parsing:** Most programming languages support YAML (Python `import yaml`, Java `SnakeYAML`, Go, JS, C#).

---

## 5. Basic YAML Syntax
**Key-Value Pair:**
```yaml
apple: I am a red fruit
```
**Numeric Keys:**
```yaml
1: This is a roll number
```

---

## 6. Lists
**Simple List:**
```yaml
- apple
- mango
- banana
```
**Named List:**
```yaml
cities:
  - New Delhi
  - Mumbai
  - Gujarat
```
Equivalent JSON:
```json
{
  "cities": [
    "New Delhi",
    "Mumbai",
    "Gujarat"
  ]
}
```
**Inline List:**
```yaml
cities: [New Delhi, Mumbai]
```

---

## 7. Multiple YAML Documents
```yaml
---
name: Shahe
---
city: Lucknow
---
role: DevOps
```
**Symbols:**
* `---` Start Document
* `...` End Document

---

## 8. Maps (Dictionary)
Key-value pairs are called maps.
```yaml
name: Shahe
role: DevOps
age: 22
```
Equivalent JSON:
```json
{
  "name": "Shahe",
  "role": "DevOps",
  "age": 22
}
```

---

## 9. String Data Types
```yaml
myself: Shahe Alam
fruit: "apple"
job: 'DevOps Engineer'
```
*All of the above are strings.*

---

## 10. Multi-Line Strings
**Preserve Line Breaks (`|`):**
```yaml
bio: |
  Hello
  My name is Shahe
  I am learning DevOps
```
Output:
```text
Hello
My name is Shahe
I am learning DevOps
```

**Convert to Single Line (`>`):**
```yaml
message: >
  This
  will
  become
  one line
```
Output:
```text
This will become one line
```

---

## 11. Numbers
**Integer:** `number: 5473`  
**Float:** `marks: 98.76`

---

## 12. Boolean Values
**False:** `value: false` (Equivalent: `no`, `n`, `N`, `FALSE`)  
**True:** `value: true` (Equivalent: `yes`, `y`, `Y`, `TRUE`)

---

## 13. Explicit Type Declaration
* **Integer:** `age: !!int 22`
* **String:** `name: !!str Shahe`
* **Boolean:** `active: !!bool true`

---

## 14. Different Number Formats
* **Decimal:** `value: !!int 45`
* **Negative:** `value: !!int -45`
* **Binary:** `value: !!int 0b11001`
* **Octal:** `value: !!int 06574`
* **Hexadecimal:** `value: !!int 0x45`
* **Large Number:** `value: !!int +540_000` (Output: `540000`)

---

## 15. Sequences
Sequence = List
```yaml
student:
  - marks
  - name
  - roll_no
```
**Inline Sequence:** `cities: [New Delhi, Mumbai]`

---

## 16. Sparse Sequence
Empty values allowed.
```yaml
sparse:
  - hello
  - how
  -
  - are
```

---

## 17. Nested Sequences
```yaml
fruits:
  -
    - mango
    - apple
    - banana
  -
    - marks
    - roll_no
    - date
```

---

## 18. Nested Maps
Map inside map.
```yaml
name: Shahe
role:
  age: 22
  job: DevOps Engineer
```
Equivalent JSON:
```json
{
  "name": "Shahe",
  "role": {
    "age": 22,
    "job": "DevOps Engineer"
  }
}
```

---

## 19. Comments
```yaml
# This is a comment
name: Shahe
```

---

## ⚠️ YAML Rules (Very Important)

* **Rule 1:** Use spaces only. Do NOT use tabs.
  * ✅ Good:
    ```yaml
    person:
      name: Shahe
    ```
  * ❌ Bad: (Using Tab)
* **Rule 2:** Indentation matters.
* **Rule 3:** Usually use 2 spaces for indentation.

---

## 🎯 DevOps Interview Questions (YAML)

### Beginner
1. What is YAML?
2. Why is YAML used?
3. YAML vs JSON?
4. What is Serialization?
5. What is Deserialization?

### Intermediate
1. What are Maps?
2. What are Sequences?
3. Difference between `|` and `>`?
4. What are Boolean values in YAML?
5. Why is indentation important?

### Advanced
1. How does Kubernetes use YAML?
2. How does Docker Compose use YAML?
3. How does GitHub Actions use YAML?
4. What are multiple YAML documents (`---`)?
5. What is YAML parsing?
