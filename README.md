# hwpx-form-filler

**English** · [한국어](#한국어)

A tiny Python script that fills table cells in Korean Hangul (`.hwpx`) application forms from a single JSON file.

Many Korean contests and public offices still ask for forms in Hangul format, where you type values into the empty cell next to each label. This tool lets you fill them without the Hangul word processor, which helps a lot when you fill the same form again and again.

- No third-party packages (Python 3.8+).
- Keeps the original fonts and table layout.
- Supports `.hwpx` only. Convert an old `.hwp` file with Hangul's "Save as → hwpx" first.

## Usage

```bash
python hwpx_fill.py dump form.hwpx                    # list cells with index and text
python hwpx_fill.py fill form.hwpx filled.hwpx spec.json
```

In most forms, **the cell right after a label is the value cell**. See [`examples/spec.example.json`](examples/spec.example.json).

| key | meaning |
|---|---|
| `label` | text the target cell starts with |
| `lines` | content to write; one item = one paragraph |
| `offset` | how many cells after the label (default 1; 0 = the label cell itself) |
| `nth` | which match to use when the same label appears more than once (0-based) |
| `para_style`, `char_style` | paragraph / character style IDs (leave empty to keep the cell's own style) |
| `replace` | plain text replacement, e.g. checkbox `□` → `■` or date blanks |

Always open the result in Hangul once to check it. Line layout is recalculated when Hangul opens the file. Do not commit JSON or output files that contain personal data.

License: MIT

---

## 한국어

한글(.hwpx) 신청서·서식의 표 칸을 JSON 한 장으로 채우는 작은 파이썬 스크립트입니다.

공모전 참가신청서나 관공서 서식처럼 「칸 이름 옆 빈칸에 값을 넣는」 문서를 매번 손으로 채우는 일이 번거로워서 만들었습니다. 한글 프로그램 없이도 채울 수 있고, 같은 서식을 여러 번 채울 때 특히 편합니다.

- 외부 패키지가 필요 없습니다(Python 3.8 이상).
- 원본 서식의 글꼴과 칸 모양은 그대로 둡니다.
- `.hwpx`(새 형식)만 지원합니다. 옛 `.hwp` 파일은 한글에서 「다른 이름으로 저장 → hwpx」로 바꾼 뒤 쓰세요.

## 쓰는 법

### 1) 칸 목록 보기

```bash
python hwpx_fill.py dump 서식.hwpx
```

```
[  7] 성명
[  8] (empty)
[  9] 생년월일
[ 10] (empty)
```

번호 순서대로 칸이 나옵니다. 보통 **칸 이름 바로 다음 칸이 값을 넣을 칸**입니다.

### 2) 채울 내용을 JSON으로 적기

```json
{
  "fills": [
    {"label": "성명", "lines": ["홍길동"]},
    {"label": "생년월일", "lines": ["2000.01.01"]},
    {"label": "(300자", "offset": 0, "lines": ["안내문이 들어 있던 칸은 그 칸 자체를 바꿉니다."]},
    {"label": "생년월일", "nth": 1, "lines": ["2000.01.01"]}
  ],
  "replace": [
    ["□ 동의함", "■ 동의함", 1]
  ]
}
```

| 키 | 뜻 |
|---|---|
| `label` | 찾을 칸의 글자(앞부분만 맞으면 됩니다) |
| `lines` | 넣을 내용. 한 줄이 한 문단이 됩니다 |
| `offset` | 칸 이름에서 몇 칸 뒤에 넣을지. 기본 1, 0이면 그 칸 자체 |
| `nth` | 같은 이름의 칸이 여러 개일 때 몇 번째인지(0부터) |
| `para_style`, `char_style` | 문단·글자 모양 번호(보통 비워 두면 원래 칸의 모양을 따릅니다) |
| `replace` | 서식 안의 글자를 그대로 바꿉니다. 체크박스 □ → ■, 날짜 칸 등에 씁니다 |

예시는 [`examples/spec.example.json`](examples/spec.example.json)에 있습니다.

### 3) 채우기

```bash
python hwpx_fill.py fill 서식.hwpx 채운서식.hwpx spec.json
```

결과 파일을 한글에서 열어 칸이 잘 들어갔는지 꼭 한 번 확인하세요. 줄 배치는 한글이 파일을 열 때 다시 계산합니다.

## 알아 두면 좋은 점

- 서명 칸은 이름만 글자로 들어갑니다. 서명 이미지가 필요한 제출처라면 한글에서 직접 넣으세요.
- 개인정보(생년월일, 연락처)가 들어간 JSON과 결과 파일은 공개 저장소에 올리지 마세요.
- 서식마다 칸 구성이 다르니 먼저 `dump`로 확인하는 것이 가장 빠릅니다.

## 만든 사람

비개발자가 AI와 함께 일을 줄이며 만든 도구입니다. 고칠 점이나 다른 서식에서 안 되는 경우는 이슈로 알려 주세요.

## 라이선스

MIT
