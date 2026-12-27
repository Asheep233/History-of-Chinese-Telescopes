# 图 14　100ED 页为什么会出现 80ED 的文件名？

[二稿第 15 页](../../originals/draft-2.pdf#page=15) · [旧图 16](../../originals/images/F-0242ae0c5ba3.jpg) · [分幅索引](panels.csv#L10) · [原独立复核输入 VIS-067](../independent/visual-input.csv#L68) · [留图备选](retained.csv#L12)

**两页确实共用调焦座配图。** 2026-12-27 复取到 [100ED 商品页 E/19](https://www.company7.com/orion/telescopes/orion100EDf9.html)和 [80ED 商品页](https://www.company7.com/orion/telescopes/orion80EDf7.5.html)的 HTML。右侧近照的小图 `src` 和外层放大图 `href` 在两页分别相同。两幅现均可逐件对图，原先只读到 100ED 图说的记录由这次结果补足。文件名本身无法证明哪个网页先使用照片，两款实物零件是否相同、能否互换仍无从判定。

若两幅都获准保留，B2-P015-L005 可试读为“图 14　Company Seven 的 Orion 100ED 镜筒。右为该站 80ED 和 100ED 商品页共用的调焦座配图。” 正文 B2-P015-L006 的焦距和出瞳可另行复算。照片取用、裁切和授权尚待核定。

**整篇转载和单张图片分查。** [Company Seven 使用条款](https://www.company7.com/terms.html)与 [2026 年 3 月 6 日存档](https://web.archive.org/web/20260306050136id_/http://www.company7.com/terms.html)逐字节相同。文档使用条件列到非营利组织刊物转载整篇文章须保留署名等内容，并请预先通知。另有修改、分发方面的限制。图 14 拼排两处商品图，仍需核两幅各自的摄影者、获准版本及可用范围。证据键见 [C07-1、C07-2](permission-sources.csv#L7)。

## 两对链接和四个文件

二稿嵌图与旧图 16 逐字节一致，1392 × 355。旧图已经拼排并重新编码。下表以左侧矩形 `0 100 692 255`、右侧矩形 `869 0 1224 355` 比较，右、下边界不含。前两行来自 100ED 页，后两行在两个商品页同时出现。尺寸来自解码，字节数按实际文件计。

| 分幅与网页文件 | 像素 | 字节 | 灰度相关 | RGB 每通道平均绝对差 |
|---|---:|---:|---:|---:|
| 左 · [小图](https://www.company7.com/orion/graphics/Orion100edota650146.jpg) | 650 × 146 | 61,288 | 0.99951 | 2.122 |
| 左 · [放大图](https://www.company7.com/orion/graphics/Orion100edota828187.jpg) | 828 × 187 | 99,351 | 0.99948 | 2.418 |
| 右 · [小图](https://www.company7.com/orion/graphics/Orion80EDFocuser300300.jpg) | 300 × 300 | 52,574 | 0.99923 | 3.531 |
| 右 · [放大图，直接缩放](https://www.company7.com/orion/graphics/Orion80EDFocuser500476.jpg) | 500 × 476 | 88,227 | 0.83442 | 30.295 |
| 右 · 同一放大图，上方补 24 行白边后再缩放 | 500 × 500 | 同上 | 0.99924 | 5.825 |

- **左幅。** 两图的像素差都很小，分幅表用与网页内嵌图一致的小图作对照。源代码的 `img` 标签中另有 `56,374 Bytes` 字样，带英寸符号的描述里引号不成对。可见图说写 61,288，后者与实得小图相符。不能将标签中的另一数字当成第五份取图证据。
- **右幅。** 直接把长方形放大图拉成正方形会使上轮、侧螺丝和锁紧旋钮错位。保持原比例，先把差的 24 行分配到上下两边。枚举 25 种整行位置，以网页小图作参照，全放在上方时相关最高，达到 0.99997，每通道平均差 1.884。再将这一方形构图与二稿分幅比较，得到末行。计算只用于辨认画面，未改原图。不能据此断言制图者下载了哪一个尺寸。
- **旁证。** [Cloudy Nights 第 839507 串](https://www.cloudynights.com/forums/topic/839507-dpac-test-orion-100ed-doublet/)可检索正文中，2022 年 9 月 3 日第 18 帖的 Jon Isaacs 并列右侧放大图和 100ED 页。第 20 帖引用上述地址，不重复计证。第 22 帖另提换件猜想。二手镜经历和网页配图另记。

## 复核办法

在仓库根目录用 Pillow 运行 `python -B tools/check_panels.py --company DIR`。把两份 HTML 原响应分别按下表保存，四份 JPEG 原样命名。程序检查摘要、原链接、尺寸，在内存中复算表内的两种差异和白边位置。[通用分幅方法](panels.md)另列。这里只公布核对记录。

| 本地核对名 | SHA-256 |
|---|---|
| p100.html | `d8983411293cd54edc79d1269aac55848e99fb6ab683849c5e0c2d2fc17ccdc8` |
| p80.html | `95e0ae960877cc3f4b35126bba9afa1c68d215af0110df00b2acbea5f918db8b` |
| 14-1.img | `c2886b2c7c14544049716ebe662da4b052b419bd3d08ca4957a1aac11bde54a4` |
| 14-1-large.img | `b70a2896ba9a3b0dc9677150928cafab8bda24329c2037089749068e062fd03c` |
| 14-2.img | `67a031da2c3e28f4a4ca65518d6f6887338c425eba2b3527a66390b8f658d17e` |
| 14-2-large.img | `24c08abaa32f0a247643c051fc2c62275be11c7a8e08f2886ec914b6d6f4f64b` |

## 公开存档的边界

2026-12-27 以 2010-01-01 为目标日查 Internet Archive 的可用性索引。下表是各地址独立返回的最近记录，时间为 UTC。各条时间不同，现已分别取得回放正文与图件。版本核对用[存本索引](../../research/cases/catalog-versions.csv)中的 SHA-256。

|对象|索引所列捕获时间|历史入口|
|---|---|---|
|[100ED 页面](https://archive.org/wayback/available?url=www.company7.com%2Forion%2Ftelescopes%2Forion100EDf9.html&timestamp=20100101)|2010-01-01 13:35:21|[页面](https://web.archive.org/web/20100101133521/http://www.company7.com:80/orion/telescopes/orion100EDf9.html)|
|[80ED 页面](https://archive.org/wayback/available?url=www.company7.com%2Forion%2Ftelescopes%2Forion80EDf7.5.html&timestamp=20100101)|2010-05-24 15:08:14|[页面](https://web.archive.org/web/20100524150814/http://www.company7.com:80/orion/telescopes/orion80EDf7.5.html)|
|[小图地址](https://archive.org/wayback/available?url=www.company7.com%2Forion%2Fgraphics%2FOrion80EDFocuser300300.jpg&timestamp=20100101)|2010-09-24 17:10:46|[小图](https://web.archive.org/web/20100924171046/http://company7.com/orion/graphics/Orion80EDFocuser300300.jpg)|
|[大图地址](https://archive.org/wayback/available?url=www.company7.com%2Forion%2Fgraphics%2FOrion80EDFocuser500476.jpg&timestamp=20100101)|2010-12-29 02:59:25|[大图](https://web.archive.org/web/20101229025925/http://company7.com/orion/graphics/Orion80EDFocuser500476.jpg)|

两份 2010 年 HTML 都以同一对调焦座相对路径链接小图与大图。两份 2010 年 JPEG 与本次同名取件逐字节相同。向前再查，得到两道时间界限。

- **图址。** [2003-08-31 的 80ED 页](https://web.archive.org/web/20030831012722/http://www.company7.com:80/orion/telescopes/orion80EDf7.5.html)与 [2004-08-14 的 100ED 页](https://web.archive.org/web/20040814013842/http://company7.com/orion/telescopes/orion100EDf9.html)都已经写入这对调焦座路径。100ED 页还含镜筒两条路径。可说早期页面共用图址，不能据此确定哪天初次上传。
- **文件。** 2006-05-25 分别取得[镜筒小图](https://web.archive.org/web/20060525033058/http://www.company7.com/orion/graphics/Orion100edota650146.jpg)、[镜筒大图](https://web.archive.org/web/20060525033122/http://www.company7.com/orion/graphics/Orion100edota828187.jpg)、[调焦座小图](https://web.archive.org/web/20060525033133/http://www.company7.com/orion/graphics/Orion80EDFocuser300300.jpg)和[调焦座大图](https://web.archive.org/web/20060525033109/http://www.company7.com/orion/graphics/Orion80EDFocuser500476.jpg)的存档，摘要各与本页上表的 JPEG 一致。日期是存档日，不用 2006 年的字节替 2003、2004 年的页面担保当时所见图像。

**English** · The archived 2003 and 2004 pages share the same focuser image paths. All four JPEG captures from 2006 match current files. For each panel of figure 14 we checked both the inline JPEG and the linked enlargement. A 24-pixel white top margin explains the difference in framing. Exact file choice, part interchangeability and publication permission remain open.
