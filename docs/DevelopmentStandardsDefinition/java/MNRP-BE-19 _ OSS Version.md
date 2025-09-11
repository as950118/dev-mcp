# MNRP-BE-19 : OSS Version

**페이지 ID**: 2107245225  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245225/MNRP-BE-19+OSS+Version  
**최종 수정**: 2025-08-13T10:02:55.164Z  
**작성자**: 최두영  
**경로**: MNRP-BE-19 : OSS Version

---

| **작성자** | **작성일** | **비고** |
| --- | --- | --- |
|  | 2025.07.10 | 최초 작성 |
|  | 2025.07.15 | spring ga 최신버전으로 변경(jdk21 호환이 가능한 버전) |
|  | 2025.08.04 | 사용하지 않는 라이브러리 제거 및 버전 최신화 |
|  | 2025.08.05 | 라이브러리 포함 관계 하위 제거 |
|  |  |  |

none

## 1. 개요

프로젝트를 JDK 21 기반으로 업그레이드하면서 Spring Boot 3.5.4와 호환되는 주요 라이브러리 버전을 검증하고, 안정적인 운영 환경 구성을 위한 표준 버전을 정립한 내용입니다

---

## 2. 권장 통일 버전 리스트(Java 21기준)

### JDK 21 호환 라이브러리 버전 리스트

| 구성 요소 | 최신 버전 |
| --- | --- |
| **Spring Boot** | **3.5.4 (GA)** |
| **Spring Cloud** | **2025.0.0 (GA)** |
| **Testcontainers** | **1.21.3** |
| **Gradle** | **8.14.3** |
| **Spring Dependency Management** | **1.1.7** |

## 3. Spring Boot 프로젝트 의존성 구성 (최신 버전 기준)

### 웹 프레임워크

```java
// Spring MVC
implementation("org.springframework.boot:spring-boot-starter-web")
implementation("org.springframework.boot:spring-boot-starter-actuator")
implementation("org.springframework.boot:spring-boot-starter-validation")
implementation("org.springframework.boot:spring-boot-starter-aop")

```

### 데이터베이스

```java
// Spring Data JPA
implementation("org.springframework.boot:spring-boot-starter-data-jpa")
implementation("org.springframework.boot:spring-boot-starter-data-redis")
implementation("org.springframework.boot:spring-boot-starter-data-elasticsearch")

// MariaDB + HikariCP
runtimeOnly("org.mariadb.jdbc:mariadb-java-client:3.4.1")

// QueryDSL
implementation("com.querydsl:querydsl-jpa:5.1.0:jakarta")
annotationProcessor("com.querydsl:querydsl-apt:5.1.0:jakarta")
annotationProcessor("jakarta.persistence:jakarta.persistence-api")
annotationProcessor("jakarta.annotation:jakarta.annotation-api")

// 테스트용 H2
testRuntimeOnly("com.h2database:h2:2.2.224")
```

### 보안

```java
// Spring Security (기본)
implementation("org.springframework.boot:spring-boot-starter-security")
```

### 메시징

```java
// Kafka
implementation("org.springframework.kafka:spring-kafka")
testImplementation("org.springframework.kafka:spring-kafka-test")

// RabbitMQ
implementation("org.springframework.boot:spring-boot-starter-amqp")
```

### 클라우드

```java
// Spring Cloud
implementation("org.springframework.cloud:spring-cloud-starter-gateway")
implementation("org.springframework.cloud:spring-cloud-starter-openfeign")
```

### 검색 엔진

```java
// OpenSearch
implementation("org.opensearch.client:opensearch-java:2.18.0")
implementation("org.opensearch.client:opensearch-rest-client:2.18.0")
implementation("org.opensearch:opensearch-core:2.18.0")

// HTTP Client
implementation("org.apache.httpcomponents.client5:httpclient5:5.4.0")
implementation("org.apache.httpcomponents.core5:httpcore5:5.3.0")
implementation("org.apache.httpcomponents.core5:httpcore5-h2:5.3.0")

// Elasticsearch
implementation("org.elasticsearch.client:elasticsearch-rest-high-level-client:7.17.15")
```

### 캐시

```java
// Caffeine
implementation("org.springframework.boot:spring-boot-starter-cache")
implementation("com.github.ben-manes.caffeine:caffeine:3.1.8")
```

### API 문서화

```java
// SpringDoc OpenAPI
implementation("org.springdoc:springdoc-openapi-starter-webmvc-ui:2.7.0")
```

### 유틸리티

```java
// Apache Commons
implementation("org.apache.commons:commons-compress:1.27.1")
implementation("commons-io:commons-io:2.17.0")
implementation("org.apache.commons:commons-lang3:3.17.0")
implementation("org.apache.commons:commons-math3:3.6.1")
implementation("org.apache.commons:commons-collections4:4.5.0-M2")

// JSON 처리
implementation("com.google.code.gson:gson:2.13.1")

// 파일 처리
implementation("org.apache.poi:poi:5.3.0")
implementation("org.apache.poi:poi-ooxml:5.3.0")

// 기타
implementation("com.github.f4b6a3:tsid-creator:5.2.6")
implementation("com.googlecode.libphonenumber:libphonenumber:8.13.27")
implementation("io.netty:netty-resolver-dns-native-macos:4.1.114.Final:osx-aarch_64")  // ⬆️ 4.1.107 → 4.1.114
```

### 모니터링

```java
// P6Spy
implementation("com.github.gavlyukovskiy:p6spy-spring-boot-starter:1.9.0")

// Batch
implementation("org.springframework.boot:spring-boot-starter-batch")
testImplementation("org.springframework.batch:spring-batch-test")
```

### 개발 도구

```java
// Lombok
compileOnly("org.projectlombok:lombok:1.18.36")
annotationProcessor("org.projectlombok:lombok:1.18.36")

// DevTools
developmentOnly("org.springframework.boot:spring-boot-devtools")
annotationProcessor("org.springframework.boot:spring-boot-configuration-processor")

```

### 테스트

```java
// Spring Boot Test (junit, mockito 포함)
testImplementation("org.springframework.boot:spring-boot-starter-test")

// Testcontainers
testImplementation("org.testcontainers:junit-jupiter")
testImplementation("org.testcontainers:mariadb")
testImplementation("org.testcontainers:kafka")
testImplementation("org.testcontainers:elasticsearch")
```

### 빌드 플러그인

```java
plugins {
    java
    id("org.springframework.boot") version "3.5.4"
    id("io.spring.dependency-management") version "1.1.7"
    id("org.springdoc.openapi-gradle-plugin") version "1.9.0"
    id("jacoco") version "0.8.12"
}
```

### BOM 관리 (최신 호환 버전)

```java
dependencyManagement {
    imports {
        mavenBom("org.springframework.boot:spring-boot-dependencies:3.5.4")
        mavenBom("org.springframework.cloud:spring-cloud-dependencies:2025.0.0")
        mavenBom("org.testcontainers:testcontainers-bom:1.21.3")
    }
}

```

### Java 설정

```java
java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}
```

---

## 4. Spring Boot 프로젝트 의존성 정리

### 1. 웹 프레임워크

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Boot Web | spring-boot-starter-web | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Spring Boot Actuator | spring-boot-starter-actuator | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Spring Boot Validation | spring-boot-starter-validation | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Spring Boot AOP | spring-boot-starter-aop | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |

### 2. 데이터베이스

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Data JPA | spring-boot-starter-data-jpa | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-data-jpa> |
| Spring Data Redis | spring-boot-starter-data-redis | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-data-redis> |
| Spring Data Elasticsearch | spring-boot-starter-data-elasticsearch | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-data-elasticsearch> |
| MariaDB | mariadb-java-client | 3.4.1 | LGPL 2.1 | <https://mariadb.org> |
| QueryDSL | querydsl-jpa | 5.0.0 | Apache 2.0 | <http://querydsl.com> |
| QueryDSL APT | querydsl-apt | 5.0.0 | Apache 2.0 | <http://querydsl.com> |
| H2 Database | h2 | 2.2.224 | MPL 2.0/EPL 1.0 | [https://www.h2database.com](https://www.h2database.com/) |

### 3. 보안

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Security | spring-boot-starter-security | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-security> |

### 4. 메시징

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Kafka | spring-kafka | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-kafka> |
| Spring Kafka Test | spring-kafka-test | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-kafka> |
| Spring AMQP | spring-boot-starter-amqp | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-amqp> |

### 5. 클라우드

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Cloud Gateway | spring-cloud-starter-gateway | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-cloud-gateway> |
| Spring Cloud OpenFeign | spring-cloud-starter-openfeign | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-cloud-openfeign> |

### 6. 검색 엔진

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| OpenSearch Java | opensearch-java | 2.8.1 | Apache 2.0 | <https://opensearch.org> |
| OpenSearch REST Client | opensearch-rest-client | 2.11.0 | Apache 2.0 | <https://opensearch.org> |
| OpenSearch Core | opensearch-core | 2.11.0 | Apache 2.0 | <https://opensearch.org> |
| Apache HttpClient5 | httpclient5 | 5.2.3 | Apache 2.0 | <https://hc.apache.org> |
| Apache HttpCore5 | httpcore5 | 5.2.3 | Apache 2.0 | <https://hc.apache.org> |
| Apache HttpCore5 H2 | httpcore5-h2 | 5.2.3 | Apache 2.0 | <https://hc.apache.org> |
| Elasticsearch Client | elasticsearch-rest-high-level-client | 7.17.15 | Apache 2.0 | <https://www.elastic.co> |

### 7. 캐시

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Cache | spring-boot-starter-cache | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-framework> |
| Caffeine | caffeine | 3.1.8 | Apache 2.0 | <https://github.com/ben-manes/caffeine> |

### 8. API 문서화

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| SpringDoc OpenAPI | springdoc-openapi-starter-webmvc-ui | 2.2.0 | Apache 2.0 | <https://springdoc.org> |

### 9. 유틸리티

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Apache Commons Compress | commons-compress | 1.25.0 | Apache 2.0 | <https://commons.apache.org/proper/commons-compress> |
| Commons IO | commons-io | 2.15.1 | Apache 2.0 | <https://commons.apache.org/proper/commons-io> |
| Apache Commons Lang3 | commons-lang3 | 3.14.0 | Apache 2.0 | <https://commons.apache.org/proper/commons-lang> |
| Apache Commons Math3 | commons-math3 | 3.6.1 | Apache 2.0 | <https://commons.apache.org/proper/commons-math> |
| Apache Commons Collections4 | commons-collections4 | 4.5.0-M2 | Apache 2.0 | <https://commons.apache.org/proper/commons-collections> |
| Gson | gson | 2.13.1 | Apache 2.0 | <https://github.com/google/gson> |
| Apache POI | poi | 5.2.5 | Apache 2.0 | <https://poi.apache.org> |
| Apache POI OOXML | poi-ooxml | 5.2.5 | Apache 2.0 | <https://poi.apache.org> |
| TSID Creator | tsid-creator | 5.2.6 | MIT | <https://github.com/f4b6a3/tsid-creator> |
| Libphonenumber | libphonenumber | 8.13.27 | Apache 2.0 | <https://github.com/google/libphonenumber> |

### 10. 모니터링

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| P6Spy | p6spy-spring-boot-starter | 1.9.0 | Apache 2.0 | <https://github.com/gavlyukovskiy/spring-boot-data-source-decorator> |
| Spring Batch | spring-boot-starter-batch | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-batch> |
| Spring Batch Test | spring-batch-test | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-batch> |

### 11. 개발 도구

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Lombok | lombok | 1.18.34 | MIT | <https://projectlombok.org> |
| Spring Boot DevTools | spring-boot-devtools | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Spring Boot Configuration Processor | spring-boot-configuration-processor | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |

### 12. 테스트

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Boot Test | spring-boot-starter-test | BOM 관리 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Testcontainers JUnit | testcontainers (junit-jupiter) | BOM 관리 | MIT | <https://java.testcontainers.org/> |
| Testcontainers MariaDB | testcontainers (mariadb) | BOM 관리 | MIT | <https://java.testcontainers.org/> |
| Testcontainers Kafka | testcontainers (kafka) | BOM 관리 | MIT | <https://java.testcontainers.org/> |
| Testcontainers Elasticsearch | testcontainers (elasticsearch) | BOM 관리 | MIT | <https://java.testcontainers.org/> |

### 13. BOM (Bill of Materials)

| 오픈소스명 | Dependency명 | 버전 | 라이센스 | 오픈소스 출처 |
| --- | --- | --- | --- | --- |
| Spring Boot Dependencies | spring-boot-dependencies | 3.5.4 | Apache 2.0 | <https://spring.io/projects/spring-boot> |
| Spring Cloud Dependencies | spring-cloud-dependencies | 2025.0.0 | Apache 2.0 | <https://spring.io/projects/spring-cloud> |
| Testcontainers BOM | testcontainers-bom | 1.21.3 | MIT | <https://java.testcontainers.org/> |

## (참조)BOM 관리 설명

- "BOM 관리"로 표시된 의존성들은 해당 BOM(Bill of Materials)에서 버전을 관리합니다
- Spring Boot 관련 의존성들은 `spring-boot-dependencies` BOM에서 관리
- Spring Cloud 관련 의존성들은 `spring-cloud-dependencies` BOM에서 관리
- Spring Cloud GCP 관련 의존성들은 `spring-cloud-gcp-dependencies` BOM에서 관리
- Testcontainers 관련 의존성들은 `testcontainers-bom`에서 관리
