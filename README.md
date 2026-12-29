# Break The Camera

[English](README_EN.md) · **简体中文**

一个可互动的 3D 小型相机博物馆。你可以旋转相机观察外观，拆开机身，再通过爆炸图查看镜头组和机芯的结构。

## 馆藏

| 相机 | 年份 | 成像介质 |
| --- | --- | --- |
| Minolta TC-1 | 1996 | 35 mm 胶片 |
| Contax T3 | 2001 | 35 mm 胶片 |
| Sony RX1 | 2012 | 全画幅数码 |

## 参观与拆解

1. 从馆藏列表选择相机，拖动模型切换观察角度。
2. 点击 **DISASSEMBLE** 拆开机身，再点击 **BREAK** 展开零件，进入爆炸视图。
3. 通过视图按钮单独观察镜头组、机芯或去壳后的机身。
4. 点击 **ASSEMBLE** 将相机装回。

展厅用于观察相机结构。实际维护或维修请参考厂商的维修资料。

## 本地运行

下载或克隆本仓库，用支持 WebGL 2 的浏览器打开 [`index.html`](index.html)。页面内嵌了查看器和三台相机的模型，可以离线浏览。

修改展厅后，在仓库根目录运行以下命令重新构建。

```sh
npm ci
npm run build
```

[`page.html`](page.html) 定义页面布局，[`camera.js`](camera.js) 负责 Three.js 渲染和交互，[`build.mjs`](build.mjs) 将查看器和 GLB 模型打包进 `index.html`。

## 建模流程

仓库包含 Blender 工程和 GLB 导出文件。相关的 [Device 3D Replica Skill](https://github.com/jacl2010/device-3d-replica-skill) 介绍了如何根据参考照片和规格资料复刻实体设备。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。
