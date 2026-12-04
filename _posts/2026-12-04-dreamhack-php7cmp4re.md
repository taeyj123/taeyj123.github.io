---
title: "[Dreamhack] php7cmp4re Write-Up"
date: 2026-12-04 21:07:13 +0900
categories: [CTF / Wargame, Web Hacking]
tags: [dreamhack, web-hacking, writeup]
toc: true
---

## 문제

- URL: https://dreamhack.io/wargame/challenges/1113
- PHP 7.4 페이지에서 조건에 맞는 두 입력값을 찾아 플래그를 획득하는 문제다.

## 풀이

원문의 조건은 다음과 같다.

```php
if($input_1!= "" && $input_2!= ""){
if(strlen($input_1) < 4){
    if($input_1 < "8" && $input_1 < "7.A" && $input_1 > "7.9"){
        if(strlen($input_2) < 3 && strlen($input_2) > 1){
            if($input_2 < 74 && $input_2 > "74"){
                echo "</br></br></br><pre>FLAG\n";
                echo $flag;
                echo "</pre>";
            } else echo "<br><br><br><h4>Good try.</h4>";
        } else echo "<br><br><br><h4>Good try.</h4><br>";
    } else echo "<br><br><br><h4>Try again.</h4><br>";
} else echo "<br><br><br><h4>Try again.</h4><br>";
} else{
    echo '<br><br><br><h4>Fill the input box.</h4>';
}
```

`input1`은 4글자 미만이어야 한다. 원문 설명에 따르면 비교는 ASCII 순서로 이루어지므로 `7.` 뒤에 `9`보다 크고 `A`보다 작은 기호를 둔다. 예시는 `7.:`이다.

`input2`는 정확히 두 글자여야 한다. 정수 `74`와 비교할 때 숫자로 시작하지 않는 문자열은 0으로 변환되고, 문자열 `"74"`와 비교할 때는 사전식 비교가 된다. 원문의 예시는 `ab`다.

### Flag (마우스를 올리면 확인 가능)

![Flag](/assets/img/posts/dreamhack-php7cmp4re/image3.png){: .flag-spoiler }
