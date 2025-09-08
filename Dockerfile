# Python 3.11 slim 이미지 사용
FROM python:3.11-slim

# 작업 디렉토리 설정
WORKDIR /app

# 시스템 의존성 설치 (SSH 도구들을 위한 필수 패키지)
RUN apt-get update && apt-get install -y \
    openssh-client \
    sshpass \
    expect \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# requirements.txt 복사 및 Python 의존성 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드 복사
COPY . .

# 환경변수 설정
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV SSH_HOST=172.10.40.173
ENV SSH_USER=dev
ENV SSH_PASSWORD=okestro2018


# 포트 노출
EXPOSE 5555

# 서버 실행
CMD ["python", "main.py"]
