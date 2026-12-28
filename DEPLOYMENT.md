# 새 레포 배포·도메인 전환

작성 기준: 2026-12-29 / 대상: linkus1919/linkus-homepage

## 현재 준비 상태

- 검토 화면 v0.16의 최신 로고·콘텐츠·디자인과 211개 게시물 표지 유지
- 기존 레포와 독립된 자동 배포 설정 완료
- 임시 주소 `/linkus-homepage/`와 최종 도메인 `/` 경로 모두 검증
- 새 레포 생성 완료, GitHub 업로드·Actions 실행과 도메인 전환을 순서대로 진행
- 기존 운영 사이트와 DNS는 아직 변경하지 않음

## 1. 새 레포 먼저 공개

README의 순서대로 `main`과 GitHub Actions Pages를 설정합니다
아직 `linkus.ai.kr`을 Custom domain에 넣거나 소유 인증하지 않습니다
GitHub에서 다른 소유자의 미인증 도메인을 인증하면 기존 사이트에서 즉시 해제될 수 있습니다
임시 주소에서 홈페이지, 메뉴, 이미지, 네트워크 검색, 더보기, 모바일 화면을 확인합니다

## 2. 가비아 관리권 확인

링커스가 관리하는 가비아 계정으로 로그인합니다
로그인 후 `linkus.ai.kr`이 실제 관리 목록에 있는지, DNS 편집·갱신이 가능한지 확인합니다
등록 명의, 계정 복구 연락처, 갱신 안내 연락처와 결제·자동갱신 설정을 확인하고 링커스가 계속 관리할 수 있도록 정리합니다
도메인 만료일은 실제 관리 화면에서 확인합니다
계정 비밀번호·인증코드는 공개 레포나 채팅에 기록하지 않습니다

## 3. 기존 도메인 인증 상태 확인

새 주소 검토와 가비아 접근 확인을 마친 뒤 새 계정에서 도메인 인증·연결을 진행합니다
기존 소유자의 인증이 없는 경우 직접 전환할 수 있으며, 기존 인증 때문에 진행이 막힐 때만 기존 조직 Owner에게 해제를 요청합니다

- 필요 시 기존 조직 **Settings → Pages → Verified domains**의 도메인 인증 해제 요청
- 연결이 계속 점유되어 있다면 기존 레포 **Settings → Pages → Custom domain** 해제 요청
- 기존 코드와 배포 설정은 복구용으로 보존

연결 해제 전에 기존 Pages 설정과 DNS 레코드를 기록합니다
현재 연결과 무관한 도메인·인증·메일 레코드는 삭제하지 않습니다

## 4. 새 소유자로 인증·연결

1. `linkus1919` 개인 계정 **Settings → Pages**에서 도메인 인증용 TXT 값을 발급받아 가비아에 추가하고 인증합니다
2. 새 레포 **Settings → Pages → Custom domain**에 `linkus.ai.kr`을 저장합니다
3. 가비아의 현재 레코드를 확인하여 아래 값으로 맞춥니다

| 대상 | 유형 | 연결 값 |
|---|---|---|
| linkus.ai.kr | A | 185.199.108.153 |
| linkus.ai.kr | A | 185.199.109.153 |
| linkus.ai.kr | A | 185.199.110.153 |
| linkus.ai.kr | A | 185.199.111.153 |
| www.linkus.ai.kr | CNAME | linkus1919.github.io |

A 레코드가 이미 위 값이면 바꾸지 않습니다
`www`의 기존 `linkus20th.github.io` 값은 새 소유자 주소로 바꿉니다
불필요한 중복 레코드를 추가하거나 전체 DNS 영역을 덮어쓰지 않습니다
인증된 새 TXT 레코드는 유지합니다

4. **Actions → Deploy Linkus to GitHub Pages → Run workflow**를 다시 실행합니다
5. DNS 확인과 인증서 발급 후 **Enforce HTTPS**를 켭니다
6. `https://linkus.ai.kr`과 `https://www.linkus.ai.kr`의 HTTPS·리디렉션, 하위 페이지 직접 접근, 이미지와 모바일 메뉴를 확인합니다

GitHub Actions 배포에서는 레포의 CNAME 파일만으로 Custom domain 설정이 바뀌지 않습니다
DNS 반영·인증서 발급에 시간이 걸릴 수 있으므로 무중단을 보장하지 않습니다

## 복구

새 레포에서는 정상 배포 커밋으로 되돌린 뒤 Actions를 다시 실행합니다
기존 소유자 사이트로 돌아가야 한다면 새 도메인 인증이 기존 소유자의 사용을 막을 수 있으므로 기존 담당자와 인증·연결을 함께 되돌립니다
기존 원본과 전체 Git 기록 백업은 별도로 저장한 v0.15 인계 패키지에 보관되어 있습니다

## 공식 근거

- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- https://github.com/actions/configure-pages/blob/v5/action.yml
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages
