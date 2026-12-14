# PuffArc CJK Pop

面向游戏界面、标题和按钮的粗体字。简繁中文、韩文、日文、英文和单色符号可以在同一个 TTF 中混排。

![PuffArc CJK Pop 多语言排版样张](preview.png)

## 使用字体

下载 [PuffArcCJKPop-Regular.ttf](商用成品/PuffArcCJKPop-Regular.ttf)，安装后搜索 **PuffArc CJK Pop**，或直接将 TTF 导入游戏引擎。字体默认已是粗体。随游戏分发字体时，请一并保留 [版权声明和许可文件](商用成品/Licenses/) 及 [OFL 1.1 全文](OFL.txt)。

版本 1.000 包含 47,018 个有可见字形的码位，覆盖全部 11,172 个现代韩文音节。适合横排，中日共用汉字以中文造型为主。表情为单色，暂不支持复杂组合表情。带浊音的假名和韩文建议使用 NFC 预组合文本。

## 字体来源

这是基于九款开源字体制作的衍生字体。项目调整了字形比例、圆角、字宽和基线，重新绘制了 `y`、`4`、`<` 和 `>`。各上游字形的版权归原作者所有。

| 用途 | 主要来源 |
| --- | --- |
| 汉字 | [荆南波波黑 v1.710](https://github.com/maoken-fonts/KNBobohei/releases/tag/v1.710)、[Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) |
| 韩文 | [Noto Sans KR](https://github.com/google/fonts/tree/main/ofl/notosanskr) |
| 假名 | [Zen Kaku Gothic New](https://github.com/google/fonts/tree/main/ofl/zenkakugothicnew) |
| 拉丁字母、数字与标点 | [Figtree](https://github.com/google/fonts/tree/main/ofl/figtree)、[Dongle](https://github.com/google/fonts/tree/main/ofl/dongle) |
| 符号与表情 | [Noto Sans Symbols](https://github.com/google/fonts/tree/main/ofl/notosanssymbols)、[Noto Sans Symbols 2](https://github.com/google/fonts/tree/main/ofl/notosanssymbols2)、[Noto Emoji](https://github.com/google/fonts/tree/main/ofl/notoemoji) |

## 从源码构建

使用 Python 3.13，在仓库根目录运行：

```sh
python -m pip install -r requirements.txt
python prepare.py
python 研究/build.py
```

`prepare.py` 按 [来源清单](商用成品/Licenses/NOTICE.txt) 下载九个上游字体，校验 SHA-256 后写入 `研究/候选/`。若上游更新导致摘要不一致，需取得清单中对应版本的 TTF，放入提示的路径后再次运行。构建结果在 `商用成品/`，逐字来源表在 `研究/来源.tsv`。

## 许可

字体及随附构建脚本按 [SIL Open Font License 1.1](OFL.txt) 提供。允许免费商用、嵌入、修改和再分发。字体不得单独出售。分发修改版时须保留版权及许可声明、遵守保留字体名条款，并继续按 OFL 1.1 发布字体。使用字体的游戏可以收费和闭源。
