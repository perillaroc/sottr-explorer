# SOTTR Explorer

[![CI](https://github.com/perillaroc/sottr-explorer/actions/workflows/ci.yml/badge.svg)](https://github.com/perillaroc/sottr-explorer/actions/workflows/ci.yml)
[![GitHub Release](https://img.shields.io/github/v/release/perillaroc/sottr-explorer)](https://github.com/perillaroc/sottr-explorer/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

《古墓丽影：暗影》（Shadow of the Tomb Raider，Windows Steam 版）的**本地只读**存档分析工具。
查看收集进度、缺失条目、相对位置与攻略，原存档不会被改动。

中文文档：https://sottr-explorer.perillaroc.wang/

## 功能

- **概览**：查看整体与区域进度、本次会话中的进度变化，并在存档更新后按需刷新。
- **全收集**：按必收口径列出缺失条目，区分故事收集品、DLC 与挑战古墓。
- **收集计划**：按区域、子关卡和类别整理未收集条目，导出 HTML / CSV 清单。
- **位置与攻略**：在地图底图上标出相对位置，或提供文字指引与外部攻略链接。
- **诊断**：查看状态判断的原始证据与数据来源。

判断基于存档中实际出现的 ID；无法确定时会明确标为「未知」。

## 下载与运行

从 [Releases](https://github.com/perillaroc/sottr-explorer/releases/latest) 下载 `SOTTR-Explorer-<版本>-windows-x64.zip`，解压后运行其中的 exe，无需安装。
压缩包与 exe 均附 SHA-256 校验和。

- 仅支持 64 位 Windows 10 / 11 的 Steam 版游戏，不提供安装包。
- 需要 WebView2；Windows 11 已内置，Windows 10 缺失时需从 Microsoft 官网安装。
- 可执行文件未签名，首次运行可能出现 SmartScreen 提示。

## 使用

1. 启动应用，选择存档；默认扫描 `文档\Shadow of the Tomb Raider\*.dat`，也可手动选择。
2. 等待分析完成，切换「概览 / 全收集 / 收集计划 / 区域与收集」。
3. 点击条目查看位置、获取方式与攻略。

应用全程只读，不写回、修复、改名或删除存档；不联网、不上传数据，也没有账号或遥测。
外部攻略由系统浏览器打开，导出仅支持本地目录且不会覆盖已有文件。

地图显示的是**关卡内相对位置**，不是世界坐标或导航路线；无底图或无坐标的条目提供文字指引。

## 许可

代码采用 [MIT](LICENSE)。地图底图与游戏数据事实不随 MIT 授权，各自保留原权利。
第三方来源与许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 和 [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)。

本项目是非官方工具，与 Square Enix / Crystal Dynamics 无从属关系。
