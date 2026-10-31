# 원본 지침 이관표

원본은 reference/agents.original.md에 바이트 그대로 보존했다. 새 core는 항상 필요한 계약이고, 세부 절차는 skills/에서 작업별로 로드한다. 아래 줄 범위는 첨부 원문의 줄 번호이다. 약 1,650행이라는 표현은 마지막 개행을 포함한 표시 차이를 허용한다.

| 원문 범위 | 원래 내용 | 새 위치 |
|---|---|---|
| 1-59 | Core Role, Main-Agent Ownership | core Authority and ownership |
| 63-107 | Repository Intent and Context | core Reconstruct; eng-project-state |
| 111-144 | Multi-Agent Engineering Model | core Collaboration; eng-bounded-collaboration |
| 148-291 | Capability Routing, main not bound to tier | core Collaboration; brand names replaced with capability roles |
| 295-404 | Delegation policy/context/output | eng-bounded-collaboration |
| 408-480 | Parallelism, idling, redundancy | core Collaboration; eng-bounded-collaboration |
| 485-515 | OpenCode and Command Code | core Tools; installation discovery, native adapters |
| 519-564 | Graphify and architecture mapping | core Tools; eng-project-state; Graphify profile |
| 568-617 | Integration authority/conflict resolution | core Collaboration; eng-design-decisions |
| 621-672 | Engineering work loop/design before implementation | core Method; eng-design-decisions |
| 676-758 | Explain architecture, not just diff | core Communication; eng-knowledge-transfer |
| 762-817 | Shared knowledge/understanding checks | eng-knowledge-transfer |
| 819-895 | Meaningful test policy | core Evidence; eng-evidence-validation |
| 899-934 | Real execution/baselines/environment | core Evidence; validation and performance skills |
| 938-962 | ML numerical connectivity | eng-numerical-ml |
| 966-999 | Performance engineering | eng-performance |
| 1003-1021 | Security-sensitive work | eng-security-boundaries |
| 1025-1048 | Decision traceability | eng-design-decisions |
| 1052-1092 | Evidence-based progress | core Communication; eng-knowledge-transfer |
| 1096-1128 | Completion criteria | core Evidence; eng-evidence-validation |
| 1132-1190 | Persistent repo ownership/init | eng-repository-discipline |
| 1194-1323 | Branch/worktree/main Git ownership | core Repository; eng-repository-discipline |
| 1327-1450 | Commits, dirty tree, diff review/messages | eng-repository-discipline |
| 1453-1545 | Experiments, integration, remote mutation, convergence | core Repository; eng-repository-discipline |
| 1550-1573 | Failure handling | eng-systematic-debugging |
| 1577-1633 | Quality-preserving cost and routing heuristic | core Collaboration/Failure |
| 1637-1649 | Final main ownership principle | core Authority and ownership |

## 명시적으로 조정한 부분

- Main Codex Agent를 main agent로 일반화했다. 역할을 Luna/Sol이라는 제품명 대신 검증된 역량과 위험으로 분류했다.
- 원문의 테스트 삭제 지시는 기존 테스트의 보호 계약을 확인한 뒤 대체/제거하도록 구체화했다. 낮은 가치처럼 보인다는 이유만으로 삭제하지 않는다.
- 외부 플러그인과 문서가 core나 권한을 자동 변경하지 못하도록 경계를 명시했다.
- 문맥/모델/하네스 변경 시 기존 HANDOFF를 갱신하는 절차를 추가했다.
- ASCII 코드 및 한국어 설명 선호는 이전 사용자 작업 선호를 반영하되, 제품의 국제화 문자열 등 실제 기능 요구는 허용했다.
- 테스트 우선 접근은 허용하지만 강제 TDD 의식이나 기존 코드 삭제 명령은 채택하지 않았다.
- 원문에 두 번 등장하는 31번 제목은 번호 자체를 의미 계약으로 취급하지 않았다.

핵심 정책의 변경은 설치 과정에서 임의로 다시 해석하지 않는다. 사용자가 원문과 다른 결정을 명시하면 변경 사유와 영향 범위를 기록한다.
