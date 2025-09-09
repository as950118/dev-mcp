# MNRP-BE-9.1 : Cryption/Encryption 설계

**페이지 ID**: 2107245533  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107245533/MNRP-BE-9.1+Cryption+Encryption  
**최종 수정**: 2025-08-13T10:00:45.796Z  
**작성자**: 최두영  
**경로**: MNRP-BE-9.1 : Cryption/Encryption 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.24 | 초안 작성 |

---

none

---

# 1. 개요

본 문서는 Okestro CMP 플랫폼에서 사용되는 암호화(Encryption) 및 해싱(Hashing) 시스템의 설계와 구현 방안을 정의합니다.

시스템은 대칭키 암호화(AES-256-GCM)와 단방향 해싱(SHA3-256)을 통해 민감한 데이터의 기밀성과 무결성을 보장하며, 솔트 기반 키 파생과 안전한 랜덤 생성을 통해 보안 강도를 극대화합니다.

---

# 2. 목적

- 사용자 개인정보, 인증 토큰, 설정 정보 등 민감한 데이터에 대한 강력한 암호화 보호 체계를 구축하여 데이터 유출 시에도 원본 정보를 보호합니다.
- 패스워드 해싱, 데이터 무결성 검증, 디지털 서명 등에 활용할 수 있는 안전한 단방향 해싱 메커니즘을 제공하여 인증 시스템의 보안성을 강화합니다.
- 모듈화된 암호화 서비스 구조를 통해 다양한 암호화 알고리즘을 일관된 방식으로 사용할 수 있도록 하여 개발 생산성을 향상시키고, 향후 보안 요구사항 변경이나 새로운 암호화 표준 도입 시 유연하게 대응할 수 있도록 합니다.

---

# 3. 구조

## 3-1. 모듈 구조

| **요소** | **설명** |
| --- | --- |
| **secret-core** | 암/복호화를 진행할 때 공통적으로 사용하는 요소를 묶은 모듈 |
| **sha3-256 modue** | SHA3-256 단방향 암호화 알고리즘이 구현된 모듈 |
| **aes-256 module** | AES-256 양방향 암호화 알고리즘이 구현된 모듈 |
| **…** | 다른 암호화 알고리즘이 구현된 모듈 |

## 3-2. 상속 구조

| **요소** | **설명** |
| --- | --- |
| **Secret Service** | 단방향, 양방향 암호화 알고리즘에 공통적으로 사용되는 요소 및 행위 정의 |
| **HashingSecretService** | 단방향 암호화 알고리즘만 사용되는 요소 및 행위 정의 |
| **SymmetricSercetService** | 양방향 암호화 알고리즘만 사용되는 요소 및 행위 정의 |
| **SecretLogger** | 암/복호화 행위에서 발생하는 로그를 공통된 양식을 위한 클래스 |
| **sha3-256 구현체** | CMP 기본 단방향 암호화 알고리즘 구현체 |
| **aes-256 구현체** | CMP 기본 양방향 암호화 알고리즘 구현체 |

---

# 4. 알고리즘

CMP 암호화 정책은 **SHA3-256**, AES-256 알고리즘을 기본 정책으로 사용하고, 사업에 필요한 요건에 따라서 암호화 알고리즘을 변경할 수 있도록 인터페이스를 제공합니다.

| **암호화 구분** | **암호화 방식** | **비고** |
| --- | --- | --- |
| 단방향 | SHA3-256 | 암호화 알고리즘 : 커스텀 영역 |
| 양방향 | AES-256 | 암호화 알고리즘 : 커스텀 영역 |

---

# 5. 응답 마스킹

CMP 시스템에서는 양방향 암호화(AES-256)를 통해 복호화된 민감한 데이터가 클라이언트에게 전달될 때 보안상의 이유로 마스킹 처리를 적용합니다. 이는 네트워크 전송 구간에서의 데이터 노출 위험을 최소화합니다.

**기본 정책으로 응답에 대한 마스킹 없고, 다운로드시 사용자 식별 데이터나 개인 정보 노출 이슈시 응답 마스킹 진행**

## 5-1. 마스킹 정책

| 데이터 유형 | 마스킹 규칙 | 예시 |
| --- | --- | --- |
| **패스워드** | 전체 마스킹 | password123 → \*\*\*\*\*\*\*\* |
| **개인정보** | 부분 마스킹 | 홍길동 → 홍\*동 |
| **이메일** | @ 앞 부분 마스킹 | user@example.com  → u\*\*\*@example.com |
| **카드번호** | 앞 4자리, 뒤 4자리만 표시 | 1234-5678-9012-3456  → 1234-**\*\*\*\***-9012-\*\*\*\* |

## 5-2. 마스킹 적용 시점

1. **다운로드** : 다운로드시 사용자를 식별 할 수 있는 데이터
2. **API 응답 직전**: 복호화된 원본 데이터를 마스킹 처리하여 클라이언트에 전송
3. **로그 기록 시**: 민감한 데이터가 로그에 기록될 때 자동 마스킹 적용
4. **에러 메시지**: 예외 상황에서 민감 정보가 에러 메시지에 포함되지 않도록 마스킹

## 5-3. 구현 방향

- **@JsonIgnore** 또는 **@JsonProperty** 어노테이션을 활용한 직렬화 레벨 마스킹
- **ResponseEntity** 래퍼를 통한 응답 데이터 후처리 마스킹
- JPA 사용시, **Converter**을 이용한 마스킹

---

# 6. 구현

**SecretService(interface)**

양방향, 단방향 모두에게 사용되는 행위 및 정보 정의

```java
package com.okestro.common.secret;

import com.okestro.common.utils.StringUtils;
import java.security.SecureRandom;
import java.util.Base64;

interface SecretService {

  SecureRandom secureRandom = new SecureRandom();

  /**
   * 평문을 암호화
   * @param plainText 암호화할 평문
   * @return 인코딩된 암호문
   */
  String encrypt(String plainText);

  /**
   * 평문을 솔트와 함께 암호화
   * @param plainText 암호화할 평문
   * @param salt      사용할 솔트
   * @return 인코딩된 암호문
   */
  String encryptWithSalt(String plainText, String salt);

  /**
   * 평문을 시스템 솔트와 함께 암호화
   * @param plainText 암호화할 평문
   * @return 인코딩된 암호문
   */
  String encryptWithSystemSalt(String plainText);

  /**
   * 유효하지 않은 평문인지 검사
   * @param plaintText 유효성 검사 대상 평문
   * @return true : 유효하지 않은 평문, false : 유효한 평문
   */
  default boolean isInValidPlainText(String plaintText) {
    return StringUtils.isEmptyStrict(plaintText);
  }

  /**
   * 유효하지 않은 솔트인지 검사
   * @param salt 유효성 검사 대상 솔트
   * @return true : 유효하지 않은 솔트, false : 유효한 솔트
   */
  default boolean isInValidationSalt(String salt) {
    return StringUtils.isEmptyStrict(salt);
  }

  /**
   * 랜덤 솔트 생성
   * @param saltLength 솔트 길이(32 : 256bit)
   * @return 생성된 솔트 문자열
   */
  default String generateSalt(int saltLength) {
    byte[] saltBytes = new byte[saltLength];
    secureRandom.nextBytes(saltBytes);
    return Base64.getEncoder().encodeToString(saltBytes);
  }
}
```

**HashingSecretService(interface) : 단방향**

단방향에서 사용되는 행위 및 정보 정의

```java
package com.okestro.common.secret;

public interface HashingSecretService extends SecretService {

  /**
   * 솔트가 포함된 해시값 검증
   * @param plainText 검증할 평문
   * @param hashedText 해시 형태의 문자열
   * @param salt 암호화에 사용된 솔트
   * @return true : 유효한 해시값, false : 유효하지 않은 해시값
   */
   boolean verifyWithSalt(String plainText, String hashedText, String salt);

  /**
   * 솔트 없는 해시값 검증
   * @param plainText 검증할 평문
   * @param hashedText 해시 형태의 문자열
   * @return true : 유효한 해시값, false : 유효하지 않은 해시값
   */
   boolean verify(String plainText, String hashedText);

  /**
   * 시스템 솔트 해시값 검증
   * @param plainText 검증할 평문
   * @param hashedText 해시 형태의 문자열
   * @return true : 유효한 해시값, false : 유효하지 않은 해시값
   */
  boolean verifyWithSystemSalt(String plainText, String hashedText);
}
```

**SyetricSecretService(interface) : 양방향**

양방향에서 사용되는 행위 및 정보 정의

```java
package com.okestro.common.secret;

public interface SymmetricSecretService extends  SecretService {

  /**
   * 솙트 없는 암호화된 데이터 복호화
   * @param encryptedText 인코딩된 암호문
   * @return 복호화된 평문
   */
  String decrypt(String encryptedText);

  /**
   * 시스템 솔트로 암호화된 데이터 복호화
   * @param encryptedText 인코딩된 암호문
   * @return 복호화된 평문
   */
  String decryptWithSystemSalt(String encryptedText);

  /**
   * 솔트 기반 암호화된 데이터 복호화
   * @param encryptedText 인코딩된 암호문
   * @param salt 복호화에 사용할 솔트
   * @return 복호화된 평문
   */
  String decryptWithSalt(String encryptedText, String salt);

}
```
