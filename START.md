# 시작하기

프로그래밍을 몰라도 따라 할 수 있습니다. 순서는 **받기 → 적기 → 실행하기**입니다.

## 1. 받기

[다운로드 페이지](https://github.com/heojaewon1211-spec/ground/releases/latest)에서 내 컴퓨터에 맞는 파일을 받습니다. Python을 설치하지 않아도 됩니다.

| 컴퓨터 | 파일 |
|---|---|
| Windows | `ground-windows.exe` |
| Mac (M1 이후) | `ground-mac` |
| Linux | `ground-linux` |

목록에 Mac 파일이 없으면 아직 만드는 중입니다. Python이 있다면 [README의 설치 방법](README.md#설치와-실행)으로도 쓸 수 있습니다.

받은 파일의 이름을 `ground`로 바꾸고(Windows는 `ground.exe`), 새 폴더에 넣습니다.

- **Windows**에서 "Windows의 PC 보호" 창이 나오면 `추가 정보` → `실행`을 누릅니다. 돈을 내는 서명을 하지 않은 프로그램이라 나오는 창입니다.
- **Mac, Linux**는 터미널에서 그 폴더로 간 뒤 한 번만 `chmod +x ground`를 실행합니다. Mac에서 막히면 `xattr -d com.apple.quarantine ground`도 실행합니다.

## 2. 연습하기

Windows에서는 `ground.exe`를 두 번 클릭하고 `learn`을 입력합니다. Mac과 Linux에서는 `./ground learn`을 실행합니다. 9개의 짧은 연습이 나옵니다.

## 3. 적기

메모장 같은 글자 편집기를 열고 이렇게 적습니다.

```
let name = "민수"
show "안녕, {name}!"
```

`ground`가 있는 폴더에 `hello.gnd`로 저장합니다. 메모장에서는 파일 형식을 `모든 파일`로 골라야 `hello.gnd.txt`가 되지 않습니다.

## 4. 실행하기

1. 그 폴더에서 터미널을 엽니다. Windows는 폴더 창의 주소 칸에 `cmd`를 적고 Enter를 누르면 됩니다.
2. 이렇게 입력합니다.

| 컴퓨터 | 입력 |
|---|---|
| Windows | `ground hello.gnd` |
| Mac, Linux | `./ground hello.gnd` |

`안녕, 민수!`가 나오면 성공입니다.

## 문법을 몰라도 쓰는 방법

Claude에게 이렇게 부탁하고, 받은 코드를 `.gnd` 파일로 저장해 실행하면 됩니다. `ground guide`의 결과를 함께 붙여 넣으면 Claude가 문법을 정확히 압니다.

> 아래는 Ground 언어 설명서야. 이걸로 여행 경비를 계산하는 프로그램을 만들어줘.

받은 코드가 무엇을 하는지는 `ground needs 파일.gnd`로 먼저 볼 수 있습니다. 파일을 쓰거나 명령을 실행하는 코드는 내가 허락해야만 돌아갑니다.

## 더 보기

- [예제 프로그램](examples)
- [문법 하나씩 보기](README.md#문법-하나씩-보기)
