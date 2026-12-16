# Week 1 Gemini Lab - Calculator

這是一個簡單的計算機專案，提供加法與除法功能。

## 功能
- `add(a, b)`: 回傳 `a + b` 的結果。
- `divide(a, b)`: 回傳 `a / b` 的結果。若除數為 0，則回傳 0。

## 如何使用
你可以直接在 Python 程式碼中匯入 `calc.py`：

```python
from calc import add, divide

print(add(5, 3))      # 輸出: 8
print(divide(10, 2))  # 輸出: 5.0
print(divide(10, 0))  # 輸出: 0
```

## 執行測試
使用 Python 內建的 `unittest` 模組執行測試：

```bash
python3 -m unittest test_calc.py
```
