# 字形集

`GlyphSet` 类用于保存和管理一组字形。它以规范化后的码位为键保存字形，在遍历和保存文件时总是按码位的数值顺序排列。

## 创建字形集

直接实例化 `GlyphSet` 可以创建一个空字形集。也可以在创建时传入一组 `Glyph` 对象，或 `(code_point, hex_str)` 形式的元组：

``` python
from unifont_utils import Glyph, GlyphSet

empty_set = GlyphSet()
glyphs = GlyphSet([Glyph("0041", "0" * 32), ("4E00", "0" * 64)])
```

!!! note
    传入的数据中如果同一个码位重复出现，`GlyphSet` 会抛出 `ValueError` 异常。像 `"41"` 与 `0x41` 这样写法不同但指向同一码位的键，同样视为重复。

## 读写 `.hex` 文件

可以使用 `load_hex_file` 方法从 `.hex` 文件加载字形集，修改后再用 `save_hex_file` 保存为 `.hex` 文件：

``` python
glyphs = GlyphSet.load_hex_file("unifont.hex")
glyphs.save_hex_file("output.hex")
```

- 读取文件时会自动忽略空行。默认情况下 `extended=False`，只接受标准的 8×16 和 16×16 字形。如果文件中包含 4×16、12×16 或 20×16 的扩展字宽字形，请传入 `extended=True`。
- 文件中存在格式错误的行或重复码位时，`load_hex_file` 会抛出 `ValueError` 异常，并在错误信息中标明文件名和行号。
- `save_hex_file` 会按码位升序保存全部字形，使用 UTF-8 编码和 `\n` 换行符，并通过原子写入落盘。

!!! tip
    如果只想检查文件而不加载，可以使用 [`check_hex_file`](formats.md#hex-文件检查) 函数。它会列出文件中的所有问题，不会在遇到第一处错误时停止。

## 查询与遍历字形

`GlyphSet` 提供了和字典、集合相似的访问方式：

``` python
glyph = glyphs["0041"]  # 也可以写作 glyphs[0x41] 或 glyphs["41"]
maybe = glyphs.get("0042")  # 不存在时返回 None
"0041" in glyphs  # True
len(glyphs)  # 字形数量
glyphs.code_points  # 按数值排序的码位列表，如 ["0041", "4E00"]

for glyph in glyphs:
    print(glyph.label)
```

码位的不同写法（如 `"41"`、`"0041"`、`"000041"` 和 `0x41`）在内部都对应同一个键。使用 `glyphs[code_point]` 访问不存在的码位时，会抛出 `KeyError` 异常。

如果需要遍历或统计某个闭区间内的字形，可以使用 `iter_range(start, end)` 和 `count_range(start, end)` 方法：

``` python
for glyph in glyphs.iter_range("4E00", "9FFF"):
    ...

cjk_count = glyphs.count_range("4E00", "9FFF")
```

`glyphs.mapping` 属性返回内部字典的只读映射视图，键为规范化码位字符串，值为 `Glyph` 对象。

## 修改字形

`GlyphSet` 提供了四个增删改方法，分别对应不同的存在性检查规则：

| 方法 | 码位已存在时 | 码位不存在时 |
| --- | --- | --- |
| `add_glyph(glyph)` | 抛出 `ValueError` | 添加字形 |
| `update_glyph(glyph)` | 替换原有字形 | 抛出 `KeyError` |
| `set_glyph(glyph)` | 替换原有字形 | 添加字形 |
| `remove_glyph(code_point)` | 删除并返回该 `Glyph` 对象 | 抛出 `KeyError` |

前三个方法都可以传入 `Glyph` 对象，也可以传入 `(code_point, hex_str)` 元组：

``` python
glyphs.add_glyph(("0042", "0" * 32))
glyphs.update_glyph(Glyph("0042", "F" * 32))
glyphs.set_glyph(("0043", "0" * 32))
removed = glyphs.remove_glyph("0043")
```

!!! warning
    `GlyphSet` 内部保存的是 `Glyph` 对象本身。修改从字形集中取出的 `Glyph` 对象，会直接改变字形集中的内容。

    如果需要一份互不影响的独立副本，请使用 `copy()` 方法：

    ``` python
    backup = glyphs.copy()
    ```

两个字形集包含的字形完全相同时相等。字形集的合并、按范围提取和差异比较等操作，请见[批量操作](operations.md)。
