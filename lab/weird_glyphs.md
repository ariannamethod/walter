# static — a lab file that misbehaves on purpose

Curly quotes "test" the parser: 'single', "double", «guillemets», and an em—dash
that pretends to be a hyphen-minus.

```python
def witness(self, word: str) -> float:
    # evaluation must not mint state
    return self.bluemath(word, 0.0, meta)
```

Zero-width joiners hide between letters: t‍e‍s‍t. Combining marks ride on top:
é (e + ́), ñ (n + ̃). A fullwidth sentence: Ｈｅｌｌｏ　Ｗｏｒｌｄ. Ⅳ Ⅴ Ⅵ are
roman numerals, not letters. ½ ⅓ ¾ are fractions nobody asked to tokenize.
