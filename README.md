# LINKUS 홈페이지

새 운영 레포: `linkus1919/linkus-homepage`

검토 완료된 홈페이지 v0.16의 콘텐츠·디자인을 유지하고, 새 GitHub 레포 배포에 필요한 주소 처리를 추가한 v0.16.1입니다

## 최초 공개

1. `linkus1919` 계정에 `linkus-homepage`라는 **Public** 레포를 만듭니다
2. 이 폴더의 파일을 `.github` 폴더까지 포함하여 `main` 브랜치에 올립니다
3. 레포의 **Settings → Pages → Build and deployment → Source**를 **GitHub Actions**로 선택합니다
4. **Actions → Deploy Linkus to GitHub Pages → Run workflow**에서 `main`을 실행합니다
5. 성공하면 `https://linkus1919.github.io/linkus-homepage/`에서 확인합니다

임시 주소는 실제 레포 생성·배포가 완료된 뒤 열립니다
이 단계에서는 Custom domain을 비워두고 기존 홈페이지 연결을 유지합니다
초기 실행이 Pages 미설정으로 실패했다면 3번 설정 후 다시 실행합니다

## 도메인 전환

임시 주소 검토와 가비아 관리권 확인을 끝낸 다음 [도메인 전환 순서](DEPLOYMENT.md)에 따라 전환합니다
GitHub Pages의 주소를 읽어 이미지·메뉴·본문·사이트맵 경로를 자동으로 맞추므로, 주소 전환 시 홈페이지 코드를 수정할 필요는 없습니다
도메인 설정만 변경했을 때는 Actions를 다시 실행해야 합니다

## 홈페이지 수정

운영 파일과 로컬 실행 방법은 [linkus-site/README.md](linkus-site/README.md)에 있습니다
코드·본문·사진은 `linkus-site`에서 관리합니다
현재 신청 버튼은 실제 구글폼이 아직 등록되지 않아 공식 카카오톡 문의·소식으로 연결됩니다
내부 연락처 DB와 개인별 집계 명단은 이 레포에 포함하지 않습니다
