# 에이전트용 적용 절차

이 문서는 이 패키지를 받은 하네스(OMP, Codex, Hermes, Claude Code)의 에이전트가 따르는 절차다. 사람은 README.ko.md를 읽는다. 기본 적용 경로는 패키지 루트의 `install.py`이며, 에이전트는 같은 스크립트를 실행하고 스크립트가 멈춘 지점의 판단과 새 세션 확인을 맡는다.

## 언제 적용하나

- 사용자가 이 패키지(또는 그 zip)를 전달하면서 적용·설치·업데이트를 요청했거나, 다른 요청 없이 패키지만 전달했다면 아래 절차를 끝까지 수행한다.
- 사용자가 검토, 질문, 수정, 비교를 요청했다면 설치하지 않는다. 그 요청만 처리한다.

## 이 요청으로 허용되는 범위

사용자가 이 패키지를 적용하라고 전달한 것은 다음 변경을 승인한 것이다. 다시 묻지 않는다.

1. 패키지를 고정 위치 `~/.ai-profile-kit/<버전>/`에 복사한다.
2. 대상 하네스의 전역 지침 파일 한 곳에 관리 블록 하나를 추가하거나 갱신한다. 블록 바깥의 기존 내용은 보존한다.
3. manifest의 `auto_install` 스킬을 대상 하네스의 사용자 스킬 디렉터리에 설치한다. 같은 이름의 기존 스킬은 로딩 경로 밖으로 백업한다.

대상 하네스는 기본적으로 지금 실행 중인 하네스 하나다. 사용자가 "전부", "이 컴퓨터의 모든 하네스"처럼 요청했을 때만 감지된 모든 하네스에 적용한다.

허용되지 않는 것: hook, MCP, plugin, 권한·sandbox·승인 정책, 모델 설정, 프로젝트 파일 변경, 관리 블록이 아닌 옛 지침 삭제, 다른 컴퓨터에 대한 적용, 번들 스킬이 실행 중에 내려받는 바이너리(Impeccable 엔진 등). 하네스의 네이티브 승인이 홈 디렉터리 쓰기에 확인을 요구하면 그 절차를 따르고 우회하지 않는다.

## 절차

1. **하네스 확인.** 지금 실행 중인 하네스가 `omp`, `codex`, `hermes`, `claude-code` 중 무엇인지 스스로 판단한다. 넷 중 하나가 아니면 중단하고 보고한다.
2. **실행 위치 확인.** 이 세션이 사용자가 평소 쓰는 컴퓨터에서 도는지 확인한다. 원격 컨테이너, 클라우드 sandbox, 격리 worker라면 적용 효과가 그 환경에만 남는다. 이 경우 중단하고, 사용자의 컴퓨터에서 실행할 명령(`python3 install.py`)을 안내한다.
3. **준비.** zip이면 빈 임시 디렉터리에 풀고 그 안의 `ai-profile-kit-v*/`를 패키지 루트로 쓴다. `python3 --version`과 `which -a python3`로 어떤 Python이 잡히는지 확인한다. 3.9 이상이어야 하고, macOS의 `/usr/bin/python3`처럼 의도하지 않은 버전이 잡히면 사용할 실행 파일을 `PY`에 정해 두고 문서의 `python3`를 `$PY`로 읽는다. 하네스나 에이전트가 직접 `python3`를 부르는 경우에도 같은 버전이 잡히는지 본다. Windows에서는 `python3` 대신 설치된 Python 명령을 쓴다.
4. **무결성 확인.**

   ```sh
   python3 scripts/profile.py verify
   ```

5. **미리 보기.** `<harness>`를 1단계 값으로 바꾼다. 모든 하네스를 요청받았다면 `--target <harness>`를 빼고 실행한다.

   ```sh
   python3 install.py --target <harness> --dry-run
   ```

   `NEEDS_DECISION`이 나오면 그 하네스는 아무것도 바뀌지 않은 상태다. `detail`의 내용과 선택지를 사용자에게 보여주고 그 하네스는 멈춘다. 흔한 경우는 아래 표에 있다.

6. **적용.** 미리 보기에 문제가 없으면 묻지 않고 같은 옵션으로 실행한다.

   ```sh
   python3 install.py --target <harness>
   ```

7. **보고.** 출력 JSON에서 다음을 사용자에게 알린다.
   - `instruction_file`과 `instruction_status`
   - 각 스킬의 상태와 백업 위치
   - `other_files_with_core_blocks`: 다른 파일에 관리 블록이 남아 있으면 중복 로딩 가능성을 알리고 지우지 않는다.
   - `install_receipt`와 `uninstall_command`
   - `notes`
8. **새 세션 확인 안내.** 지침과 스킬은 새 세션부터 적용된다. 출력의 `next_session_check`를 그대로 안내한다. 파일을 썼다는 사실만으로 활성화됐다고 보고하지 않는다.

## 하네스별 옵션

| 하네스 | 기본 전역 지침 | 기본 스킬 위치 | 결정이 필요한 경우 |
| --- | --- | --- | --- |
| claude-code | `$CLAUDE_CONFIG_DIR/CLAUDE.md`, 없으면 `~/.claude/CLAUDE.md` | 같은 설정 디렉터리의 `skills/` | 별도 설정 디렉터리를 쓰면 `--config-dir` |
| codex | `$CODEX_HOME/AGENTS.md`, 없으면 `~/.codex/AGENTS.md` | `~/.agents/skills/` (OMP와 공유) | 비어 있지 않은 `AGENTS.override.md`가 있으면 멈춘다. 사용자가 override에 넣기로 하면 `--config-dir <Codex home> --file-name AGENTS.override.md` |
| omp | `~/.omp/agent/AGENTS.md` | `~/.agents/skills/` (Codex와 공유) | 이름 있는 프로필이 있으면 사용하는 launcher로 `omp config path`를 실행하고 그 agent 디렉터리를 `--config-dir`로 넘긴다 |
| hermes | `$HERMES_HOME/SOUL.md`, 없으면 `~/.hermes/SOUL.md` | 같은 home의 `skills/` | `HERMES_HOME` 없이 이름 있는 프로필이 있으면 `hermes profile`의 경로를 `--config-dir`로 넘긴다 |

`--config-dir`, `--file-name`, `--skills-dir`는 하네스 하나에만 쓴다(`--target <harness>`와 함께). 공통 옵션: 스킬 하나를 빼려면 `--skip-skill <이름>`, 다른 고정 위치를 쓰려면 `--install-root <경로>`.

## OMP 추가 도구 (선택, 사용자가 요청했을 때만)

`install.py`와 별개로 OMP의 `mcp.json`을 고치고 외부 패키지를 받는다. 사용자가 MCP나 도구 설치까지 요청한 경우에만 실행한다.

```sh
python3 scripts/externals.py plan --target omp      # 미리 보기, 아무것도 쓰지 않음
python3 scripts/externals.py install --target omp   # 적용, 영수증과 uninstall_command 출력
```

이미 있는 서버와 도구는 `ALREADY_PRESENT`로 두고 덮어쓰지 않는다. 적용 뒤 새 OMP 세션에서 MCP 서버가 연결되는지 확인한다. 되돌리기는 출력의 `uninstall_command`.

## 실패와 복구

- 종료 코드 0 = 대상 전부 적용. 3 = 일부 하네스가 `NEEDS_DECISION`이거나 일부 스킬이 실패. 4 = 단일 하네스 모드에서 `NEEDS_DECISION`, 아무것도 바뀌지 않음. 2 = 오류.
- 관리 블록 밖의 이전 Engineering Profile 같은 옛 프로파일이 감지되면 설치가 거부된다. 그 범위를 사용자에게 보여주고 정리 방법을 제안한다.
- 되돌리기: 출력의 `uninstall_command`. 설치 뒤에 바뀐 파일과 스킬은 덮어쓰지 않고 남긴다.
