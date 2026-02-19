# 考勤记录技能 (Attendance Tracker)

记录用户在聊天中报告的请假信息，支持 `/record {reason} {quiz}` 命令。

## 功能

- ✅ 快速记录请假（原因 + quiz）
- ✅ 自动记录当前时间
- ✅ 数据持久化（JSON）
- ✅ 简单查询接口

## 使用方法

在聊天中发送：
```
/record 感冒了 头疼发烧，需要休息
```

系统会回复确认信息：
```
✅ 已记录请假信息
时间: 2026-02-13 14:31:32
原因: 感冒了
Quiz: 头疼发烧，需要休息
```

## 数据文件

记录保存在：`skills/attendance-tracker/data/attendance.json`

## 示例记录

```json
[
  {
    "timestamp": "2026-02-13T14:31:32+08:00",
    "reason": "感冒了",
    "quiz": "头疼发烧"
  }
]
```