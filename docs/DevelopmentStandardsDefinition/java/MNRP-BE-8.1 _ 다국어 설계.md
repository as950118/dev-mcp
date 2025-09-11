# MNRP-BE-8.1 : 다국어 설계

**페이지 ID**: 2107245426  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245426/MNRP-BE-8.1  
**최종 수정**: 2025-08-13T10:00:53.311Z  
**작성자**: 최두영  
**경로**: MNRP-BE-8.1 : 다국어 설계

---

---

| **작성일** | **작성자** | **비고** |
| --- | --- | --- |
|  |  | 기본 언어 `ko_KR` → `en_US` |
|  |  | i18n을 jar 외부로 위치, 파일 교체를 통해 실시간 수정 |
|  |  | 다국어 설정을 Session → 설정 파일 적용으로 수정 |
|  |  | 초안 작성 |

16truenonelisttrue

---

# 표준 정책

MNRP-BE-8 : 다국어 표준 정책

# 개요

- 본 문서는 글로벌 서비스 대응을 위해 Spring 기반 애플리케이션에서 다국어(i18n) 지원을 위한 표준을 제시합니다.

## 목적

- 글로벌 서비스 대응을 위한 체계적인 다국어 메시지 시스템 구축
- 서비스 도메인별 독립적인 다국어 메시지 관리
- 일관된 다국어 처리 및 유지보수 체계 확립
- 운영 환경에서의 안정적인 다국어 메시지 관리

# 기본 정책

## 메시지 저장 방식

- ✅ 정적 파일 관리: `.properties` 파일 기반 메시지 관리
- 📦 배포 시 포함: 정적 리소스로 포함하여 성능과 신뢰성 확보

## 언어 설정 방식 (File)

- `application.yml` File : 설정 파일기반 언어 설정
- 기본 언어: 영어(`en_US`)

  - locale 설정 순위

    - 브라우저 설정 기반
    - 사용자가 설정한 Locale
    - 지원되지 않으면 영어로 `Default`

# 서비스 도메인별 구조 설계

## 디렉토리 구조

```
okestro-cmp-java/messages/i18n/
├── common/                    # 공통 메시지
│   ├── messages_ko.properties
│   ├── messages_en.properties
│   └── messages_ja.properties
├── finops/                     # FinOps 도메인
│   ├── messages_ko.properties
│   ├── messages_en.properties
│   └── messages_ja.properties
├── aws/                        # AWS 도메인
│   ├── messages_ko.properties
│   ├── messages_en.properties
│   └── messages_ja.properties
└── vmware/                     # VMware 도메인
    ├── messages_ko.properties
    ├── messages_en.properties
    └── messages_ja.properties
```

## 메시지 키 명명 규칙

- MNRP-BE-8 표준 정책에 따름 (MNRP-BE-8 : 다국어 표준 정책 )

  - `[도메인].[행위].[결과]` 또는 `view.[화면ID].[요소]`
- 예시
```
finops/messages\_ko.properties: cost.analysis.validation.period.required=분석 기간은 필수입니다
aws/messages\_ko.properties: ec2.instance.operation.launch.success=EC2 인스턴스가 성공적으로 시작되었습니다
common/messages\_ko.properties: system.error.internal=내부 서버 오류가 발생했습니다
```

# 번역 관리 도구

## Excel ↔ Properties 변환 도구

- ExcelToPropertiesConverter: 번역 완료된 Excel 파일을 properties 파일로 변환
- PropertiesToExcelConverter: 기존 properties 파일을 Excel로 변환하여 번역 작업 지원
- 도메인별 Excel 파일 관리 : `finops_messages.xlsx, aws_messages.xlsx, vmware_messages.xlsx`

# API 응답 표준화

## 표준 응답 구조

```json
{
  "success": true,
  "message": "사용자가 성공적으로 생성되었습니다",
  "messageCode": "user.operation.create.success",
  "data": { ... },
  "timestamp": "2025-07-21T15:53:30+09:00"
}
```

# Spring Boot 설정

## application.yml 설정

- `fallback-to-system-locale: false`

  - locale에 해당하는 메시지 파일이 없는 경우 서버 기본 언어로 적용여부
- `use-code-as-default-message: true`

  - 메시지 파일에서 특정 코드를 찾지 못한 경우 코드 자체를 기본 메시지로 사용 (`common.user.save`이 메시지 파일에 없는 경우 응답 메세지를 `“common.user.save”`로 보냄)

```yml
spring:
  messages:
    basename: file:/messages/i18n/common/messages,file:/messages/i18n/finops/messages,file:/messages/i18n/aws/messages,file:/messages/i18n/vmware/messages
    encoding: UTF-8
    fallback-to-system-locale: false
    use-code-as-default-message: true
  web:
    locale: en_US
```

# 구현

## MessageService 및 API 응답 표준화 구현

- MessageService

```java
package com.okestro.maestro.i18n;

import java.util.Locale;

/**
 * 다국어 메시지 처리를 위한 서비스 인터페이스
 */
public interface MessageService {

    /**
     * 현재 로케일에 해당하는 메시지 조회
     * @param code 메시지 코드
     * @return 메시지 문자열
     */
    String getMessage(String code);
    
    /**
     * 현재 로케일에 해당하는 메시지를 파라미터와 함께 조회
     * @param code 메시지 코드
     * @param args 메시지 파라미터
     * @return 파라미터가 적용된 메시지 문자열
     */
    String getMessage(String code, Object[] args);
    
    /**
     * 지정된 로케일에 해당하는 메시지 조회
     * @param code 메시지 코드
     * @param locale 로케일
     * @return 메시지 문자열
     */
    String getMessage(String code, Locale locale);
    
    /**
     * 지정된 로케일에 해당하는 메시지를 파라미터와 함께 조회
     * @param code 메시지 코드
     * @param args 메시지 파라미터
     * @param locale 로케일
     * @return 파라미터가 적용된 메시지 문자열
     */
    String getMessage(String code, Object[] args, Locale locale);
    
    /**
     * 현재 로케일에 해당하는 메시지를 조회하고 없는 경우 기본값 반환
     * @param code 메시지 코드
     * @param defaultMessage 기본 메시지
     * @return 메시지 문자열 또는 기본값
     */
    String getMessageWithDefault(String code, String defaultMessage);
    
    /**
     * 도메인 지정 메시지 조회
     * @param domain 도메인명 (예: common, finops, aws)
     * @param code 메시지 코드
     * @param args 메시지 파라미터
     * @return 파라미터가 적용된 메시지 문자열
     */
    String getDomainMessage(String domain, String code, Object[] args);
}

```

```java
package com.okestro.maestro.i18n;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.MessageSource;
import org.springframework.context.NoSuchMessageException;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.stereotype.Service;

import java.util.Locale;

/**
 * MessageService 구현 클래스
 * 다국어 메시지 처리를 위한 유틸리티 서비스
 */
@Service
@RequiredArgsConstructor
public class MessageServiceImpl implements MessageService {
    private final RedisTemplateService redisTemplateService;

    @Override
    public String getMessage(String code) {
        return getMessage(code, null, LocaleContextHolder.getLocale());
    }
    
    @Override
    public String getMessage(String code, Object[] args) {
        return getMessage(code, args, LocaleContextHolder.getLocale());
    }
    
    @Override
    public String getMessage(String code, Locale locale) {
        return getMessage(code, null, locale);
    }
    
    @Override
    public String getMessage(String code, Object[] args, Locale locale) {
        String cacheKey = buildCacheKey(code, locale);
        
        // Redis에서 메시지 조회
        Optional<String> cachedMessage = redisTemplateService.getValues(cacheKey);
        
        if (cachedMessage.isPresent()) {
            String message = cachedMessage.get();
            return formatMessage(message, args);
        }
        
        // 캐시에 없으면 code 자체를 반환 (기존 정책)
        return code;
    }
    
    @Override
    public String getMessageWithDefault(String code, String defaultMessage) {
        String result = getMessage(code);
        return code.equals(result) ? defaultMessage : result;
    }
    
    @Override
    public String getDomainMessage(String domain, String code, Object[] args) {
        if (!code.startsWith(domain + ".")) {
            code = domain + "." + code;
        }
        return getMessage(code, args);
    }
    
    /**
     * Redis 캐시 키 생성
     */
    private String buildCacheKey(String code, Locale locale) {
        return CacheKey.I18N_MESSAGES + ":" + locale.toString() + ":" + code;
    }
    
    /**
     * 메시지 포맷팅 (파라미터 치환)
     */
    private String formatMessage(String message, Object[] args) {
        if (args == null || args.length == 0) {
            return message;
        }
        
        try {
            MessageFormat formatter = new MessageFormat(message);
            return formatter.format(args);
        } catch (Exception e) {
            // 포맷팅 실패 시 원본 메시지 반환
            return message;
        }
    }
  
}
```


프로젝트 내부에 i18n을 사용하는 경우

```java
package com.okestro.maestro.i18n;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.MessageSource;
import org.springframework.context.NoSuchMessageException;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.stereotype.Service;

import java.util.Locale;

/**
 * MessageService 구현 클래스
 * 다국어 메시지 처리를 위한 유틸리티 서비스
 */
@Service
public class MessageServiceImpl implements MessageService {

    private final MessageSource messageSource;
    
    @Autowired
    public MessageServiceImpl(MessageSource messageSource) {
        this.messageSource = messageSource;
    }
    
    @Override
    public String getMessage(String code) {
        return getMessage(code, null, LocaleContextHolder.getLocale());
    }
    
    @Override
    public String getMessage(String code, Object[] args) {
        return getMessage(code, args, LocaleContextHolder.getLocale());
    }
    
    @Override
    public String getMessage(String code, Locale locale) {
        return getMessage(code, null, locale);
    }
    
    @Override
    public String getMessage(String code, Object[] args, Locale locale) {
        try {
            return messageSource.getMessage(code, args, locale);
        } catch (NoSuchMessageException e) {
            return code; // 메시지 키를 반환
        }
    }
    
    @Override
    public String getMessageWithDefault(String code, String defaultMessage) {
        return messageSource.getMessage(code, null, defaultMessage, LocaleContextHolder.getLocale());
    }
    
    @Override
    public String getDomainMessage(String domain, String code, Object[] args) {
        // 도메인이 이미 메시지 코드에 포함되어 있는지 확인
        if (!code.startsWith(domain + ".")) {
            // 도메인 접두사 추가
            code = domain + "." + code;
        }
        return getMessage(code, args);
    }
}
```

## 번역 관리 도구 구현

- MNRP-BE-8 표준 정책에 따름 (MNRP-BE-8 : 다국어 표준 정책 )

## 테스트 및 검증

```java
package com.okestro.maestro.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.MessageSource;
import org.springframework.context.i18n.LocaleContextHolder;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

@RestController
@RequestMapping("/common/i18n")
public class I18nDemoController {

    private final MessageSource messageSource;
    
    @Autowired
    public I18nDemoController(MessageSource messageSource) {
        this.messageSource = messageSource;
    }
    
    @GetMapping("/test")
    public ResponseEntity<Map<String, String>> testI18n() {
        // 현재 요청의 Locale 정보 가져오기
        Locale currentLocale = LocaleContextHolder.getLocale();
        
        Map<String, String> messages = new HashMap<>();
        
        // 공통 메시지
        messages.put("saveButton", messageSource.getMessage("common.button.save", null, currentLocale));
        
        // FinOps 도메인 메시지
        messages.put("billingTitle", messageSource.getMessage("finops.billing.title", null, currentLocale));
        
        // AWS 도메인 메시지
        messages.put("instanceTitle", messageSource.getMessage("aws.instance.title", null, currentLocale));
        
        // 파라미터가 있는 메시지 (예: "{0}에 오신 것을 환영합니다, {1}님!")
        String welcomeMsg = messageSource.getMessage("common.welcome", 
            new Object[]{"Maestro", "사용자"}, currentLocale);
        messages.put("welcome", welcomeMsg);
        
        return ResponseEntity.ok(messages);
    }
}
```