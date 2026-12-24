# 辰华电化学工作站数据整理

用于 Codex 的辰华 CH Instruments 数据整理技能：检查已观察的 BIN 布局、导出 CSV、指导 RHE 和电流密度换算，并与 SciFig 配合生成可编辑科学图和统一离线 HTML。

入口：[SKILL.md](SKILL.md)

## 安装

将本仓库放入 `~/.codex/skills/chi-electrochem-data`，然后调用 `$chi-electrochem-data`。

## 范围与依赖

- 严格解析脚本仅依赖 Python 3 标准库，支持已观察的 LSV、CV、OCPT 文件布局，不是所有辰华版本的通用解码器。
- 异常点数或文件长度不一致会拒绝导出，并记录在 manifest.json。
- 绘图流程需要相应科学绘图库；SciFig 工程和 HTML 模板由独立的 SciFig 技能提供。本仓库不包含其前端库。
- HTML 打包工具适配已观察的 Studio 3.2 单图模板。保存和切换流程仍需在目标浏览器验证。
- 本仓库不包含实验原始数据。示例电解液、面积和 pH 不是新实验的默认值。
