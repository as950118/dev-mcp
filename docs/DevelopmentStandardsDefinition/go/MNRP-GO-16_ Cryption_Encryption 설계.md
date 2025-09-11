# MNRP-GO-16: Cryption/Encryption 설계

**페이지 ID**: 2107310570  
**스페이스**: None (None)  
**URL**: https://okestro.atlassian.net/spaces/OC3/pages/2107310570/MNRP-GO-16+Cryption+Encryption  
**최종 수정**: 2025-08-13T10:26:52.503Z  
**작성자**: 최두영  
**경로**: MNRP-GO-16: Cryption/Encryption 설계

---

| 작성자 | 작성일 | **비고** |
| --- | --- | --- |
|  | 2025.07.31 | 초안 작성 |

none

## 1. 개요

Okestro CMP 플랫폼은 민감 데이터 보호를 위해 AES-256-GCM(양방향), SHA3-256(단방향) 기반의 암호화/해싱 시스템을 제공합니다.
Clean Architecture 기반의 모듈 구조와, 표준화된 마스킹 정책, 보안 로그, 유연한 인터페이스를 통해 보안성과 확장성을 모두 확보합니다.

---

## 2. 주요 목표

- 개인정보, 토큰 등 민감 데이터의 안전한 암호화/복호화 및 해싱
- 솔트 기반 키 파생 및 안전한 랜덤 생성
- 마스킹 정책을 통한 응답/로그/에러 내 정보 노출 방지
- 모듈화된 서비스 구조로 유지보수 및 확장성 강화

---

## 3. 아키텍처 구성도

---

## 4. 주요 컴포넌트 설명

- **ISecretService**: 암호화/해싱 공통 인터페이스 (Encrypt, GenerateSalt 등)
- **IHashingSecretService**: 단방향 해싱(검증 포함) 인터페이스 (SHA3-256 등)
- **ISymmetricSecretService**: 양방향 암호화/복호화 인터페이스 (AES-256-GCM 등)
- **hSha3HashService**: SHA3-256 해싱 구현체
- **Aes256GcmService**: AES-256-GCM 암호화/복호화 구현체
- **마스킹/SecretLogger**: 민감 데이터 마스킹 정책 및 보안 로그 처리

---

## 5. 마스킹 정책 예시

| 데이터 유형 | 마스킹 규칙 | 예시 |
| --- | --- | --- |
| 패스워드 | 전체 마스킹 | password123 → \*\*\*\*\*\*\*\*\*\*\* |
| 이름 | 부분 마스킹 | 홍길동 → 홍\*동 |
| 이메일 | @ 앞 마스킹 | [user@example.com](mailto:user@example.com) → u\*\*\*@example.com |
| 토큰/키 | 앞 4자리만 표시 | abc123def456 → abc1\*\*\*\*\*\*\*\* |
| 카드번호 | 앞/뒤 4자리만 표시 | 1234-5678-9012-3456 → 1234-\*\*\*\*-\*\*\*\*-3456 |

---

## 6. 보안 및 확장 고려사항

- 환경변수/외부 저장소 기반 키·솔트 관리
- crypto/rand 등 표준 라이브러리 사용
- 에러/로그 평문 노출 금지, 마스킹 자동 적용
- 인터페이스 기반 구조로 신규 알고리즘 추가 용이

---

## 7. 구현
```go
package secretcore

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"crypto/sha3"
	"encoding/base64"
	"errors"
	"fmt"
	"io"
	"os"
	"regexp"
	"strings"
)

// ISecretService: 공통 인터페이스
// 모든 암호화/해싱 서비스의 기본 동작 정의
type ISecretService interface {
	Encrypt(plainText string) (string, error)
	EncryptWithSalt(plainText, salt string) (string, error)
	EncryptWithSystemSalt(plainText string) (string, error)
	GenerateSalt(length int) (string, error)
	IsInvalidPlainText(plainText string) bool
	IsInvalidSalt(salt string) bool
}

// IHashingSecretService: 단방향 해싱 인터페이스
// SHA3-256 등 해시 검증 기능 포함
type IHashingSecretService interface {
	ISecretService
	VerifyWithSalt(plainText, hashedText, salt string) bool
	VerifyWithoutSalt(plainText, hashedText string) bool
	VerifyWithSystemSalt(plainText, hashedText string) bool
}

// ISymmetricSecretService: 양방향 암호화 인터페이스
// AES-256-GCM 등 복호화 기능 포함
type ISymmetricSecretService interface {
	ISecretService
	Decrypt(encryptedText string) (string, error)
	DecryptWithSalt(encryptedText, salt string) (string, error)
	DecryptWithSystemSalt(encryptedText string) (string, error)
}

// systemSalt는 환경변수 또는 별도 보안 저장소에서 관리 (예시)
var systemSalt = os.Getenv("SECRETCORE_SYSTEM_SALT")

// ===== SHA3-256 단방향 해싱 구현체 =====
type hSha3HashService struct{}

func (s *hSha3HashService) Encrypt(plainText string) (string, error) {
	if s.IsInvalidPlainText(plainText) {
		return "", errors.New("invalid plainText")
	}
	h := sha3.New256()
	h.Write([]byte(plainText))
	return base64.StdEncoding.EncodeToString(h.Sum(nil)), nil
}

func (s *hSha3HashService) EncryptWithSalt(plainText, salt string) (string, error) {
	if s.IsInvalidPlainText(plainText) || s.IsInvalidSalt(salt) {
		return "", errors.New("invalid input")
	}
	h := sha3.New256()
	h.Write([]byte(plainText + salt))
	return base64.StdEncoding.EncodeToString(h.Sum(nil)), nil
}

func (s *hSha3HashService) EncryptWithSystemSalt(plainText string) (string, error) {
	return s.EncryptWithSalt(plainText, systemSalt)
}

func (s *hSha3HashService) VerifyWithSalt(plainText, hashedText, salt string) bool {
	hash, err := s.EncryptWithSalt(plainText, salt)
	if err != nil {
		return false
	}
	return hash == hashedText
}

func (s *hSha3HashService) VerifyWithoutSalt(plainText, hashedText string) bool {
	hash, err := s.Encrypt(plainText)
	if err != nil {
		return false
	}
	return hash == hashedText
}

func (s *hSha3HashService) VerifyWithSystemSalt(plainText, hashedText string) bool {
	hash, err := s.EncryptWithSystemSalt(plainText)
	if err != nil {
		return false
	}
	return hash == hashedText
}

func (s *hSha3HashService) GenerateSalt(length int) (string, error) {
	return generateSalt(length)
}

func (s *hSha3HashService) IsInvalidPlainText(plainText string) bool {
	return len(plainText) == 0
}

func (s *hSha3HashService) IsInvalidSalt(salt string) bool {
	return len(salt) == 0
}

// ===== AES-256-GCM 양방향 암호화 구현체 =====
type Aes256GcmService struct {
	key []byte // 32 bytes (256 bit)
}

func NewAes256GcmService(key string) (*Aes256GcmService, error) {
	if len(key) != 32 {
		return nil, errors.New("AES-256 key must be 32 bytes")
	}
	return &Aes256GcmService{key: []byte(key)}, nil
}

func (a *Aes256GcmService) Encrypt(plainText string) (string, error) {
	return a.EncryptWithSalt(plainText, "")
}

func (a *Aes256GcmService) EncryptWithSalt(plainText, salt string) (string, error) {
	if len(plainText) == 0 {
		return "", errors.New("invalid plainText")
	}
	block, err := aes.NewCipher(a.key)
	if err != nil {
		return "", err
	}
	gcm, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}
	nonce := make([]byte, gcm.NonceSize())
	if _, err = io.ReadFull(rand.Reader, nonce); err != nil {
		return "", err
	}
	data := []byte(plainText)
	if salt != "" {
		data = append(data, []byte(salt)...)
	}
	cipherText := gcm.Seal(nonce, nonce, data, nil)
	return base64.StdEncoding.EncodeToString(cipherText), nil
}

func (a *Aes256GcmService) EncryptWithSystemSalt(plainText string) (string, error) {
	return a.EncryptWithSalt(plainText, systemSalt)
}

func (a *Aes256GcmService) Decrypt(encryptedText string) (string, error) {
	return a.DecryptWithSalt(encryptedText, "")
}

func (a *Aes256GcmService) DecryptWithSalt(encryptedText, salt string) (string, error) {
	cipherData, err := base64.StdEncoding.DecodeString(encryptedText)
	if err != nil {
		return "", err
	}
	block, err := aes.NewCipher(a.key)
	if err != nil {
		return "", err
	}
	gcm, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}
	if len(cipherData) < gcm.NonceSize() {
		return "", errors.New("cipherText too short")
	}
	nonce, cipherText := cipherData[:gcm.NonceSize()], cipherData[gcm.NonceSize():]
	plain, err := gcm.Open(nil, nonce, cipherText, nil)
	if err != nil {
		return "", err
	}
	if salt != "" {
		plain = plain[:len(plain)-len(salt)]
	}
	return string(plain), nil
}

func (a *Aes256GcmService) DecryptWithSystemSalt(encryptedText string) (string, error) {
	return a.DecryptWithSalt(encryptedText, systemSalt)
}

func (a *Aes256GcmService) GenerateSalt(length int) (string, error) {
	return generateSalt(length)
}

func (a *Aes256GcmService) IsInvalidPlainText(plainText string) bool {
	return len(plainText) == 0
}

func (a *Aes256GcmService) IsInvalidSalt(salt string) bool {
	return len(salt) == 0
}

// ===== 공통 유틸 함수 =====
// 솔트 생성기
func generateSalt(length int) (string, error) {
	if length <= 0 {
		return "", errors.New("invalid salt length")
	}
	salt := make([]byte, length)
	if _, err := rand.Read(salt); err != nil {
		return "", err
	}
	return base64.StdEncoding.EncodeToString(salt), nil
}

// ===== 마스킹 정책 구현 =====
// 민감 데이터 마스킹 함수들
//
// 패스워드 전체 마스킹
func MaskPassword(password string) string {
	if len(password) == 0 {
		return ""
	}
	return strings.Repeat("*", len(password))
}

// 이름(홍길동 → 홍*동)
func MaskName(name string) string {
	runeName := []rune(name)
	if len(runeName) < 3 {
		return name
	}
	return string(runeName[0]) + "*" + string(runeName[len(runeName)-1])
}

// 이메일(u***@example.com)
func MaskEmail(email string) string {
	at := strings.Index(email, "@")
	if at <= 1 {
		return email
	}
	return email[:1] + strings.Repeat("*", at-1) + email[at:]
}

// 토큰/키(앞 4자리만 표시)
func MaskToken(token string) string {
	if len(token) <= 4 {
		return token
	}
	return token[:4] + strings.Repeat("*", len(token)-4)
}

// 카드번호(1234-****-****-3456)
func MaskCardNumber(card string) string {
	re := regexp.MustCompile(`([0-9]{4})[ -]?[0-9]{4}[ -]?[0-9]{4}[ -]?([0-9]{4})`)
	return re.ReplaceAllString(card, "$1---$2")
}

// ===== SecretLogger =====
// 로그 시 민감정보 자동 마스킹 예시
func SecretLog(msg string, dataType string, value string) {
	masked := value
	switch dataType {
	case "password":
		masked = MaskPassword(value)
	case "name":
		masked = MaskName(value)
	case "email":
		masked = MaskEmail(value)
	case "token":
		masked = MaskToken(value)
	case "card":
		masked = MaskCardNumber(value)
	}
	fmt.Printf("[SECRET_LOG] %s: %s\n", msg, masked)
}
```