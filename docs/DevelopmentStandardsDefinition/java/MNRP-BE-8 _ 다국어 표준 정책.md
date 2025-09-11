# MNRP-BE-8 : 다국어 표준 정책

**페이지 ID**: 2107244765  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107244765/MNRP-BE-8  
**최종 수정**: 2025-08-13T09:39:13.123Z  
**작성자**: 최두영  
**경로**: MNRP-BE-8 : 다국어 표준 정책

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.10 | 초안 작성 |
|  | 2025.07.14 | 피드백 반영하여 DB방식 제외 |
|  | 2025.07.15 | 메시지 파일 구성, 파일 위치 예시 추가 |

none

# 1. 개요

이 문서는 글로벌 서비스 대응을 위해 다국어(i18n) 메시지 시스템을 Spring 기반 애플리케이션에 설계하고 적용하는 방법을 정의합니다.

본 정책은 다국어 메시지를 DB에 저장하지 않고, 프론트엔드 및 백엔드 각각에서 정적 파일(예: messages\_\*.properties)로 관리하며, 운영 시 메시지의 실시간 변경은 지원하지 않습니다.

또한, 운영 로그에서도 다국어 메시지를 사용할 수 있도록 설계합니다.

---

# 2. 목적

- 사용자 언어 환경에 따라 동적으로 메시지를 제공하여 UX를 향상
- 시스템 전체에서 일관된 메시지 처리 및 유지보수 체계 확립
- 운영 중 다국어 메시지를 안정적으로 관리하며, 배포시 정적 리소스로 포함하여 성능과 신뢰성 확보
- 로깅 메시지도 다국어를 적용하여, 다국어 환경에서의 운영 상황을 보다 명확하게 파악

---

# 3. 언어 설정 방식 (Locale 처리)

## 구현 방식: `SessionLocaleResolver` + `LocaleChangeInterceptor`

```java
@Bean
public LocaleResolver localeResolver() {
    return new SessionLocaleResolver();
}

@Bean
public LocaleChangeInterceptor localeChangeInterceptor() {
    LocaleChangeInterceptor interceptor = new LocaleChangeInterceptor();
    interceptor.setParamName("lang");  // URL에 ?lang=ko
    return interceptor;
}

@Override
public void addInterceptors(InterceptorRegistry registry) {
    registry.addInterceptor(localeChangeInterceptor());
}
```

- 사용자 요청에 따라 언어 변경 가능 (`/page?lang=ko`)
- 브라우저와 무관하게 사용자가 원하는 언어 유지 가능

---

# 4. 메시지 구성 방식

### 구현 방식: 프론트엔드와 백엔드에서 각각 **파일로 관리(messages\_\*.properties)**

#### 기본 저장: `messages.properties` 등 다국어 파일

- 빠르고 안정적인 메시지 제공
- 개발 초기 및 고정 메시지에 적합
- 운영 중 변경의 경우, 애플리케이션 재배포 후 적용

---

# 5. 메시지 파일 구성

| **서비스 도메인** | Language | **비고** |
| --- | --- | --- |
| agent | go |  |
| collector | go |  |
| broker | go |  |
| finops | Java |  |
| aws | Java |  |
| vmware | Java |  |

파일 위치 예시 [src/main/resources/i18n/서비스도메인/message언어별]

```
src/main/resources/i18n/agent/messages.properties
src/main/resources/i18n/agent/messages_ko.properties
src/main/resources/i18n/agent/messages_ja.properties
```

Spring 설정 (`application.yml`)

```yml
spring:
  messages:
    basename: i18n/messages
    encoding: UTF-8
```

## 실제 메시지 파일 템플릿 예시

▶ messages.properties (기본 – 영어)

```yml
login.success=Login successful
login.fail=Invalid ID or password.
user.create.success=User created successfully.
error.404=Page not found.
view.dashboard.title=Dashboard
```

▶ messages\_ko.properties (한국어)

```yml
login.success=로그인 성공
login.fail=아이디 또는 비밀번호가 올바르지 않습니다.
user.create.success=사용자 생성 완료
error.404=요청하신 페이지를 찾을 수 없습니다.
view.dashboard.title=대시보드
```

▶ messages\_ja.properties (일본어)

```yml
login.success=ログイン成功
login.fail=IDまたはパスワードが無効です。
user.create.success=ユーザーの作成に成功しました。
error.404=ページが見つかりません。
view.dashboard.title=ダッシュボード
```

→ 필요 시 `messages_zh.properties`, `messages_fr.properties` 등 언어별로 추가

---

# 6. 메시지 ID 설계 전략

메시지 키는 다음 패턴을 따릅니다:

### `[도메인].[행위].[결과]` 또는 `view.[화면ID].[요소]`

| 예시 | 설명 |
| --- | --- |
| `login.success` | 로그인 성공 메시지 |
| `user.create.success` | 사용자 생성 성공 |
| `error.404` | 404 Not Found 메시지 |
| `view.dashboard.title` | UI 화면 타이틀 |

> 1. 메시지 키 목록은 Excel 또는 Google Sheet를 이용해 팀 단위로 관리
> 2. 메시지 키, 번역 상태, 수정 이력 등을 함께 기록하여 메시지 정합성을 유지

---

# 7. 메시지 사용 방법

### Java 코드

```java
String msg = messageSource.getMessage("login.success", null, LocaleContextHolder.getLocale());
```

**Vue (또는 기타 프론트엔드):**

- vue-i18n 등 외부 메시지 JSON 또는 properties 파일을 로드하여 사용
- \*\*템플릿 엔진 (Thymeleaf, JSP 등)\*\*에서도 동일한 방식으로 활용

### 예시 코드:
```vue
<spring:message code="login.success" />
```

---

# 8. 로깅 메시지 다국어 적용

- **목적:**

  - 운영 로그에도 다국어 메시지를 적용하여, 다양한 언어 환경의 로그를 적절하게 표현
- **구현 방식:**

  - 로그 출력 시 `LocaleContextHolder.getLocale()`을 통해 현재 사용자의 언어를 추출
  - `messageSource.getMessage()`를 이용해 해당 언어에 맞는 로그 메시지를 출력

### 예시 코드:
```
log.info(messageSource.getMessage("log.auth.success", null, LocaleContextHolder.getLocale()));
```
---

# 9. 자동화 전략

- **메시지 관리:**

  - Excel 또는 Google Sheet를 기반으로 메시지 키와 번역 상태를 관리
- **자동 검증:**

  - 빌드 시 메시지 키 중복 검사 및 정적 검증 도구 적용
- **CI/CD 통합:**

  - 메시지 파일의 머지 및 배포 자동화 스크립트 도입

---

# 10. 메시지 키 관리 템플릿 (Excel 구조 안내)

**관리 도구:**

- Excel 또는 Google Sheet로 관리하며, 메시지 키, 기본 메시지(영어), 번역 메시지(다국어), 번역 상태 등을 기록

### 템플릿 구성 예시

| 메시지 키 | 기본 메시지 (영어) | 한국어 메시지 | 일본어 메시지 | 번역 상태 | 비고 |
| --- | --- | --- | --- | --- | --- |
| `login.success` | Login successful | 로그인 성공 | ログイン成功 | 완료 | 로그인 성공 알림 |
| `user.create.success` | User created successfully | 사용자 생성 완료 | ユーザー作成成功 | 완료 |  |
| `error.404` | Page not found | 요청하신 페이지를 찾을 수 없습니다 | ページが見つかりません | 완료 |  |
| `view.dashboard.title` | Dashboard | 대시보드 | ダッシュボード | 완료 | UI 타이틀 |

### 관리 팁

- **Google Sheet로 협업 관리** 가능
- “번역 상태”를 조건부 서식으로 표시하면 시각적 관리 용이
- **버전 관리**는 Git 또는 Google Drive revision 사용 권장
- 팀/도메인 별 시트 분리도 가능 (예: `공통`, `회원`, `에러`, `UI` 등)

---

# 11. **메시지 자동 변환 스크립트 (Java 기반, Excel ↔ .properties)**

운영 중 다국어 메시지를 Google Sheet 또는 Excel 형식으로 관리하는 경우,
`.properties` 파일로 변환하거나, 기존 `.properties` 파일들을 병합해 Excel로 내보내기 위한 **Java 기반 자동 변환 스크립트**를 제공합니다.

- 번역 관리 → properties 파일 자동 생성
- 기존 파일 병합 → Google Sheet 공유용 Excel 생성
- Spring Boot 프로젝트에 통합 가능

## A. Excel → `.properties` 변환

#### Excel 구조 예시

| 메시지 키 | en | ko | ja |
| --- | --- | --- | --- |
| login.success | Login successful | 로그인 성공 | ログイン成功 |
| login.fail | Invalid ID or password | 아이디 또는 비밀번호 오류 | IDまたはパスワードが無効です |

Java 코드

```java
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.*;
import java.util.*;

public class ExcelToPropertiesConverter {

    public static void main(String[] args) throws Exception {
        String excelFile = "messages.xlsx";
        FileInputStream fis = new FileInputStream(excelFile);
        Workbook workbook = new XSSFWorkbook(fis);
        Sheet sheet = workbook.getSheetAt(0);

        Row header = sheet.getRow(0);
        // 언어별 컬럼 인덱스를 매핑
        Map<Integer, String> langMap = new HashMap<>();

        for (int i = 1; i < header.getLastCellNum(); i++) {
            langMap.put(i, header.getCell(i).getStringCellValue().trim());
        }

        Map<String, Properties> propMap = new HashMap<>();
        for (String lang : langMap.values()) {
            propMap.put(lang, new Properties());
        }

        for (int r = 1; r <= sheet.getLastRowNum(); r++) {
            Row row = sheet.getRow(r);
            if (row == null || row.getCell(0) == null) continue;
            String key = row.getCell(0).getStringCellValue().trim();

            for (Map.Entry<Integer, String> entry : langMap.entrySet()) {
                Cell cell = row.getCell(entry.getKey());
                if (cell != null) {
                    String val = cell.getStringCellValue().trim();
                    propMap.get(entry.getValue()).put(key, val);
                }
            }
        }

        for (String lang : propMap.keySet()) {
            try (Writer writer = new OutputStreamWriter(
                    new FileOutputStream("messages_" + lang + ".properties"), "UTF-8")) {
                propMap.get(lang).store(writer, "Generated from Excel");
                System.out.println("✅ 생성됨: messages_" + lang + ".properties");
            }
        }

        workbook.close();
        fis.close();
    }
}
```

#### 출력 결과

- `messages_en.properties`
- `messages_ko.properties`
- `messages_ja.properties`

## B. `.properties` → Excel 변환

#### 입력

- `messages_*.properties` (언어별 다국어 메시지 파일)

Java 코드
```java
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.*;
import java.nio.file.*;
import java.util.*;

public class PropertiesToExcelConverter {

    public static void main(String[] args) throws Exception {
        File folder = new File(".");
        File[] propFiles = folder.listFiles((dir, name) -> name.startsWith("messages_") && name.endsWith(".properties"));

        // 메시지 키-언어-문자열 구성 데이터 구조 생성
        Map<String, Map<String, String>> data = new TreeMap<>();
        Set<String> langs = new TreeSet<>();

        for (File file : propFiles) {
            String lang = file.getName().replace("messages_", "").replace(".properties", "");
            langs.add(lang);

            Properties prop = new Properties();
            try (InputStreamReader reader = new InputStreamReader(new FileInputStream(file), "UTF-8")) {
                prop.load(reader);
            }

            for (String key : prop.stringPropertyNames()) {
                data.computeIfAbsent(key, k -> new HashMap<>()).put(lang, prop.getProperty(key));
            }
        }

        Workbook workbook = new XSSFWorkbook();
        Sheet sheet = workbook.createSheet("Messages");
        Row header = sheet.createRow(0);
        header.createCell(0).setCellValue("메시지 키");

        int col = 1;
        Map<String, Integer> langCol = new HashMap<>();
        for (String lang : langs) {
            header.createCell(col).setCellValue(lang);
            langCol.put(lang, col++);
        }

        int rowIdx = 1;
        for (String key : data.keySet()) {
            Row row = sheet.createRow(rowIdx++);
            row.createCell(0).setCellValue(key);
            Map<String, String> map = data.get(key);
            for (String lang : map.keySet()) {
                row.createCell(langCol.get(lang)).setCellValue(map.get(lang));
            }
        }

        try (FileOutputStream out = new FileOutputStream("messages.xlsx")) {
            workbook.write(out);
            System.out.println("✅ 생성됨: messages.xlsx");
        }
        workbook.close();
    }
}

```

#### 출력 결과

- `messages.xlsx` (Google Sheet로 업로드 가능)

## 사용 순서 요약

| 사용 시점 | 변환 방향 | 사용 |
| --- | --- | --- |
| 번역 작업 후 배포 시 | Excel → properties | `ExcelToPropertiesConverter` |
| 기존 메시지를 정리/공유 시 | properties → Excel | `PropertiesToExcelConverter` |

# 12. 디렉토리 구조 예시

```
i18n/
├── messages.xlsx
├── messages_en.properties
├── messages_ko.properties
├── messages_ja.properties
├── ExcelToPropertiesConverter.java
└── PropertiesToExcelConverter.java
```

---
