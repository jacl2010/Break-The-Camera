# Break The Camera

[English](README_EN.md) · **简体中文**

一个可互动的 3D 小型相机博物馆。你可以旋转相机观察外观，拆开机身，再通过爆炸图查看镜头组和机芯的结构。

## Hasselblad XPan 初代

[打开 XPan 展厅](https://jacl2010.github.io/Break-The-Camera/#xpan) · [Blender 工程](Resources/models/XPan.blend) · [GLB](Resources/models/XPan.glb) · [建模脚本](src/modeling/xpan.py)

- **换镜头**。点击机身旁的 30、45 或 90 mm 备镜。当前镜头旋转解锁、沿光轴退出，备镜对位后旋入锁定。
- **单独拆镜头**。点击已安装的镜头或「卸下镜头」。此时点击左侧「装回机身」可重新安装，点击卸下的镜头可查看内部结构。
- **一起拆机身和镜头**。卸镜后点底部 **DISASSEMBLE**，再点 **BREAK**。点 **ASSEMBLE** 会回到卸镜状态。
- **观察画幅切换**。合上机背时操作目镜旁的画幅拨杆，再打开机背，对比标准画幅（24 × 36 mm）和宽幅（24 × 65 mm）的片门宽度。

| 默认 45 mm 与两支备镜 | 卸下镜头 |
| --- | --- |
| ![XPan · 默认 45 mm 与两支备镜](Resources/screenshots/xpan-default.jpg) | ![XPan · 卸下镜头](Resources/screenshots/xpan-detached.jpg) |
| **整机分层拆解中** | **完整爆炸图** |
| ![XPan · 整机分层拆解中](Resources/screenshots/xpan-disassemble.jpg) | ![XPan · 完整爆炸图](Resources/screenshots/xpan-break.jpg) |

### 模型核对记录

机身模型外廓约 166 × 82 × 51 mm。77 个可点选总成中，除固定中框和两枚电池外，有 74 个可移动机身件。30、45、90 mm 镜头分别有 23、21、22 个拆解总成。数量按展厅中的独立组件统计。

这次用斜视图追踪了取景器围边与侧面的衔接，拆开后核对前壳和两侧金属围壳是否整体移动。机顶共轴控件分层验证，下拨杆切换 OFF、S、C 和自拍，上层转轮调曝光补偿。

外形及机构参考[初代说明书](https://cdn.hasselblad.com/manuals/XPan_User_Manual/1.0.0.0/XPan---Manual.pdf)和[富士 TX-1 技术资料（印刷页 23–27）](https://asset.fujifilm.com/www/jp/files/2019-09/16b430409335e643908d4f8467d1c475/rd_report_ff_rd045_all.pdf#page=27)。部分齿轮参数、遮挡处的电路走线和镜片曲面仍按资料估算。

## TC-1 演示

[打开在线演示](https://jacl2010.github.io/Break-The-Camera/#tc1)

| 默认视图 | DISASSEMBLE 拆解 |
| --- | --- |
| <img src="Resources/screenshots/tc1-default.png" alt="Minolta TC-1 · 默认视图" width="100%"> | <img src="Resources/screenshots/tc1-disassemble.png" alt="Minolta TC-1 · DISASSEMBLE 拆解" width="100%"> |
| **BREAK 爆炸图** | **镜头组** |
| <img src="Resources/screenshots/tc1-break.png" alt="Minolta TC-1 · BREAK 爆炸图" width="100%"> | <img src="Resources/screenshots/tc1-optics.png" alt="Minolta TC-1 · 镜头组" width="100%"> |

## 馆藏

| 相机 | 年份 | 成像介质 |
| --- | --- | --- |
| Minolta TC-1 | 1996 | 35 mm 胶片 |
| Hasselblad XPan | 1998 | 35 mm 胶片，标准 / 宽幅 |
| Contax T3 | 2001 | 35 mm 胶片 |
| Sony RX1 | 2012 | 全画幅数码 |

## 参观与拆解

1. 从馆藏列表选择相机，拖动模型切换观察角度。
2. 点击 **DISASSEMBLE** 拆开机身，再点击 **BREAK** 展开零件，进入爆炸视图。
3. 通过视图按钮单独观察镜头组、机芯或去壳后的机身。
4. 点击 **ASSEMBLE** 将相机装回。

展厅用于观察相机结构。实际维护或维修请参考厂商的维修资料。

## 本地运行

下载或克隆本仓库，用支持 WebGL 2 的浏览器打开 [`index.html`](index.html)。页面内嵌了查看器和四台相机的模型，可以离线浏览。

修改展厅后，在仓库根目录运行以下命令重新构建。

```sh
npm ci
npm run build
```

[`page.html`](src/web/page.html) 定义页面布局，[`camera.js`](src/web/camera.js) 负责 Three.js 渲染和交互，[`build.mjs`](build.mjs) 将查看器和 GLB 模型打包进 `index.html`。

## 建模流程

Blender 工程和 GLB 导出文件位于 [`Resources/models/`](Resources/models/)。相关的 [Device 3D Replica Skill](https://github.com/jacl2010/device-3d-replica-skill) 介绍了如何根据参考照片和规格资料复刻实体设备。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。
