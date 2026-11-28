# 두드림 TM 고객관리

현재 실행·운영 준비의 단일 기준은 [현재 운영 기준](docs/CURRENT_OPERATING_BASELINE.md)입니다. **Gemini3.5 Flash-Lite 무료 전용·유료 승인 $0·직원 AI 합산 KST 하루40회·활성 직원20명/관리자5명**이며 프로젝트 전체 제공자 한도가 개인 상한보다 우선합니다. **AI 비활성·무료확인false를 유지**합니다.

기존 우분투 Docker 서버의 도메인 없는 HTTPS는 [IP HTTPS 적용 안내](docs/HTTPS_IP_SETUP.md)를 따릅니다. 적용 후에는 업데이트·시작·관리 명령에 `bash scripts/compose_https.sh`를 사용해 HTTPS 설정과 백엔드 포트 격리를 유지합니다.

직원 작업 버튼·재콜 완료 체크·AI 기능 차이와 사용 준비는 [직원 작업 안내](docs/EMPLOYEE_ACTIONS.md)를 확인하세요.

DB 저장 중복·조회 메모리 개선, 선택형 웹 프로세스 설정과 읽기 전용 용량 진단은 [DB·메모리 최적화](docs/DATABASE_MEMORY_OPTIMIZATION.md)를 확인하세요.

무료 제공자 한도와 잔여량은 활성화 전에 해당 프로젝트에서 확인합니다. 개인 40회는 상한이며 프로젝트 전체 사용량을 보장하지 않습니다.

관리자 현장/엑셀/분배·회수/고객·계정/삭제 승인/휴지통, 직원 상담 저장·오늘 및 지난 재콜·삭제 요청, 매주 일요일 23시(한국 시간) 미진행 자동 회수와 선택형 AI 보조가 구현되어 있습니다. Python3.13/Django5.2/PostgreSQL17을 사용합니다.

## 격리 검수 시작

```sh
.venv/bin/python scripts/run_final_verification.py start
.venv/bin/python scripts/run_final_verification.py test --label local-check tests.test_stage1_evidence tests.test_acceptance tests.test_free_ai_migration
.venv/bin/python scripts/run_final_verification.py stop
```

같은 label을 재사용해도 실행 ID·디렉터리·테스트 DB는 새로 생성됩니다. 결과는 `.local/verification-runs/<실행ID>/`의 `started.json`, `finished.json`, `results.json`, 구조화 로그와 테스트별 산출물로 보존합니다. 원시 요청/쿠키/비밀번호/고객정보가 들어갈 수 있는 stdout·예외 본문은 저장하지 않습니다. [네트워크 진단·증거 형식](docs/CURRENT_OPERATING_BASELINE.md)을 확인하세요.

Docker 실기 검수는 로컬 엔진이 있을 때만 실행합니다. 엔진이 없으면 미검증으로 남습니다.

```sh
.venv/bin/python scripts/verify_docker_release.py --label docker-check
```

## 로컬 가상 시연

아래는 **현재 PC의 가상자료용 데모** 실행 방법입니다. `.local/demo/site.py`와 기존 데모 설정·PostgreSQL17이 준비된 환경에서 사용합니다. `.local`은 Git 제외이므로 새 checkout에 이 도구가 있다고 가정하지 않습니다. 실제 운영 서버의 Docker 절차는 [운영 문서](docs/OPERATIONS.md)를 사용하세요.

**`start`와 `restart`는 데모 DB에 migration도 실행합니다.** 기존 DB에 미적용 migration이 있으면 실행 전에 대상·백업·복원 방식을 확인하세요. AI 작업자나 스케줄러가 이미 실행 중이면 아래 종료 순서로 먼저 종료한 뒤 재시작합니다.

### AI 없이 시작

```sh
cd /Users/hayeon/Documents/TMDB
.venv/bin/python .local/demo/site.py start --no-ai
```

웹이 이미 실행 중이라면 `start --no-ai` 대신 `restart --no-ai`를 사용합니다. 접속 주소는 **http://localhost:8010/auth/login** 입니다. 데모 DB는 `tm_demo`, 포트는 `55433`이며 아래 새 환경의 `8000` 포트와 구분합니다.

### AI 포함 시작 전 준비

현재 운영 기준은 **`AI_ENABLED=false`, `AI_FREE_TIER_CONFIRMED=false` 유지**입니다. 다음은 무료 확인과 별도 활성화 승인을 마친 뒤 사용하는 절차이며, 이 안내를 추가했다고 AI가 활성화되는 것은 아닙니다.

1. Google AI Studio에서 해당 프로젝트의 무료 등급·결제 미연결, 정확한 모델 사용 가능 여부, 현재 RPM·입력 TPM·RPD와 잔여량, 다른 앱의 공용 사용량을 확인합니다. 무료 사용을 확인할 수 없으면 비활성을 유지합니다.
2. 보호된 `.env.ai`에 `AI_PROVIDER=gemini`, `AI_MODEL=gemini-3.5-flash-lite`, `AI_USAGE_TIER=free`, `AI_MONTHLY_BUDGET_USD=0`과 실제 확인한 프로젝트 ID·한도를 설정합니다. 키는 `AI_GEMINI_API_KEY`에만 보관하며 파일 권한은 `0600`이어야 합니다. 기존 파일을 예시로 덮어쓰거나 키를 채팅·명령 인수·Git·로그에 넣지 않습니다.
3. 무료 확인과 활성화가 승인된 후에만 `AI_FREE_TIER_CONFIRMED`와 `AI_ENABLED`를 활성화합니다. 자세한 조건은 [AI 설정·키 관리](docs/AI_ACTIVATION.md)를 따릅니다. 유료 전환이나 다른 모델로 자동 전환하지 않습니다. 이 데모에서는 가상자료만 사용합니다.

### AI 포함 시작 순서

터미널 1에서 웹·DB를 시작하거나 재시작합니다. `--ai`는 루트 `.env.ai` 사용을 선택하는 옵션이며 무료 확인·활성화 설정을 대신하지 않습니다.

```sh
cd /Users/hayeon/Documents/TMDB
.venv/bin/python .local/demo/site.py restart --ai
```

브라우저에서 **http://localhost:8010/auth/login** 에 접속합니다. 웹·DB가 준비된 뒤 터미널 2에서 AI 작업자를 실행합니다.

```sh
cd /Users/hayeon/Documents/TMDB
.venv/bin/python .local/demo/site.py worker
```

주간 자동 회수와 만료 자료 정리를 사용하려면 터미널 3에서 같은 데모 DB를 사용하는 스케줄러를 실행합니다. 매주 일요일 23시 기준 기본 현장에서 직원이 보유한 미진행 배정을 배정일과 관계없이 회수합니다. AI 없이 실행할 때도 자동 회수에는 이 과정이 필요합니다.

```sh
cd /Users/hayeon/Documents/TMDB
PYTHONPATH="$PWD/.local/demo:$PWD" DJANGO_SETTINGS_MODULE=demo_settings \
  .venv/bin/python manage.py run_scheduler
```

AI 작업자와 스케줄러 터미널은 실행 상태로 유지합니다. PC가 종료되거나 절전 상태가 되면 정상 처리를 보장할 수 없습니다. 웹·DB 상태는 다음으로 확인할 수 있습니다. 이 상태 명령은 AI 작업자·스케줄러 실행 여부나 실제 AI 응답 성공을 확인하는 명령은 아닙니다.

```sh
.venv/bin/python .local/demo/site.py status
```

### 종료·재시작

1. 화면에서 저장 완료를 확인하고 새 AI 요청을 중단합니다.
2. AI 작업자 터미널에서 **Ctrl+C**를 누르고 현재 처리와 프로세스 종료를 기다립니다.
3. 스케줄러 터미널에서도 **Ctrl+C**를 누르고 종료를 기다립니다.
4. 마지막으로 웹·DB를 종료합니다.

```sh
cd /Users/hayeon/Documents/TMDB
.venv/bin/python .local/demo/site.py stop
```

데모 데이터는 보존됩니다. **브라우저만 닫으면 서버는 종료되지 않으며, `site.py stop`은 별도로 실행한 AI 작업자와 스케줄러를 종료하지 않습니다.** 다시 AI까지 사용하려면 위 시작 순서대로 실행합니다.

AI를 비활성화하고 고객관리만 계속 사용하려면 먼저 AI 작업자를 종료하고, 보호된 `.env.ai`의 `AI_ENABLED=false`를 설정한 뒤 다음으로 웹·DB를 재시작합니다. 스케줄러도 먼저 종료한 후 필요하면 다시 실행합니다.

```sh
.venv/bin/python .local/demo/site.py restart --no-ai
```

## 새 환경 준비

새 환경은 `uv.lock`/`requirements.lock`의 의존성, PostgreSQL17, 보호된 `.env`와 비활성 `.env.ai`를 준비합니다. **승인된 새 빈 DB에 한해서** migration/collectstatic/최초 관리자 생성 후 실행합니다. 기존 비밀 파일·DB를 예시로 덮지 않습니다.

```sh
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/python manage.py create_initial_admin
.venv/bin/gunicorn config.wsgi:application --config gunicorn.conf.py --worker-class gthread --threads 4
# 별도 터미널
.venv/bin/python manage.py run_scheduler
```

로컬 접속은 `http://127.0.0.1:8000/auth/login`, DB health는 `/healthz`입니다. 종료 시 앱·scheduler를 먼저 종료하고 해당 DB 관리 도구로 DB를 종료합니다. 초기/재설정 비밀번호는 변경 전 업무 API가 차단됩니다. 실제 운영에서 가상 seed·개발 DB 자격증명을 사용하지 않습니다.

## 현재 문서

- [현재 운영 기준·미확인 환경·다음 결정](docs/CURRENT_OPERATING_BASELINE.md)
- [운영·배포·백업·복원](docs/OPERATIONS.md)
- [우분투 서버 최신 코드 반영: 복사·붙여넣기 명령어](docs/SERVER_UPDATE_COMMANDS.md)
- [Docker SECRET_KEY 누락 시 기존 키 복원](docs/SERVER_ENVIRONMENT_RECOVERY.md)
- [AI 비활성·키 관리](docs/AI_ACTIVATION.md)
- [crypto.randomUUID 오류 수정·서버 정적 파일 적용](docs/REQUEST_ID_COMPATIBILITY.md)
- [HTTP 환경 전체 점검·직원 HTTPS 조건·도메인 없는 접속 방법](docs/HTTP_ENVIRONMENT_AUDIT.md)
- [직원 재로그인·비밀번호 변경 화면·HTTP 현장/고객 조회](docs/EMPLOYEE_LOGIN_ACCESS.md)
- [현재 6열 엑셀 양식·고객명 선택·루트/비고/관리자 비고·migration 적용](docs/EXCEL_TEMPLATE_GUIDANCE.md)
- [전체 현장 연락처 중복 제외·휴지통 번호 재등록·DB 변경 적용](docs/CONTACT_DUPLICATE_POLICY.md)
- [계약여부·통화결과·루트·주택보유상황 선택 목록](docs/CUSTOMER_SELECTIONS.md)
- [고객정보 빈 값(-) 편집·필터 사용법과 검증](docs/GRID_FILTERS.md)
- [고객 그리드 열 순서·관리자 편집·고객명/연락처 정정 권한](docs/CUSTOMER_GRID_EDITING.md)
- [관리자 현장명 변경 방법·중복/동시 수정 처리](docs/SITE_RENAMING.md)
- [대시보드 집계·계약 현황·연결 목록](docs/DASHBOARD_METRICS.md)
- [직원 통화·월간 일별 실적과 기록 방법](docs/EMPLOYEE_PERFORMANCE.md)
- [오늘의 TM 완료 상태·미완료 이월·검증](docs/TODAY_TM.md)
- [최종 TM 날짜·방문예정·일별 통화결과](docs/DAILY_CALL_RESULTS.md)
- [관리자 삭제 요청 일괄 승인·미완료 TM 회수](docs/ADMIN_TM_OPERATIONS.md)
- [현재 92개 검수 기준과 결과 생성](docs/ACCEPTANCE_CRITERIA.md)
- [공통 UI와 최신 로컬 검증](docs/UI_CONSISTENCY_20261116.md)
- [오래된 문서·자료·미사용 코드 정리](docs/REPOSITORY_CLEANUP_20261117.md)

대체된 단계별 설계·검수 보고서와 이전 화면 자료는 제거했습니다. 이전 버전은 Git 이력에서 확인할 수 있으며, 로컬 검수 원본은 `.local/verification-runs/`에 보존합니다.
