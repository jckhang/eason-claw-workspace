/**
 * Attendance Tracker Skill
 *
 * 记录请假信息，支持命令: /record {reason} {quiz}
 */

const fs = require('fs');
const path = require('path');

// 数据文件路径
const DATA_DIR = path.resolve(__dirname, 'data');
const DATA_FILE = path.join(DATA_DIR, 'attendance.json');

// 确保数据目录存在
if (!fs.existsSync(DATA_DIR)) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
}

/**
 * 读取现有记录
 */
function loadRecords() {
  try {
    if (fs.existsSync(DATA_FILE)) {
      const content = fs.readFileSync(DATA_FILE, 'utf-8');
      return JSON.parse(content);
    }
  } catch (err) {
    console.error('读取记录失败:', err);
  }
  return [];
}

/**
 * 保存记录
 */
function saveRecord(record) {
  const records = loadRecords();
  records.push(record);
  fs.writeFileSync(DATA_FILE, JSON.stringify(records, null, 2));
}

/**
 * 处理 /record 命令
 * @param {string} reason - 请假原因
 * @param {string} quiz - quiz内容
 * @returns {object} 记录对象
 */
function createRecord(reason, quiz) {
  const record = {
    timestamp: new Date().toISOString(),
    reason: reason.trim(),
    quiz: quiz.trim()
  };
  saveRecord(record);
  return record;
}

/**
 * 技能处理器
 * OpenClaw 技能标准接口
 */
module.exports = {
  /**
   * 匹配触发消息
   */
  match(message) {
    if (!message || typeof message !== 'string') return false;
    return /^\/record\s+.+\s+.+$/.test(message.trim());
  },

  /**
   * 执行技能
   * @param {object} context - 执行上下文
   * @param {string} context.message - 原始消息
   * @param {function} context.reply - 回复函数
   * @returns {Promise<object>} 处理结果
   */
  async execute(context) {
    const { message, reply } = context;

    try {
      // 提取参数
      const match = message.trim().match(/^\/record\s+(.+)\s+(.+)$/);
      if (!match) {
        await reply('使用格式: /record {请假原因} {quiz内容}');
        return { success: false, error: '格式错误' };
      }

      const [, reason, quiz] = match;

      // 创建记录
      const record = createRecord(reason, quiz);

      // 回复确认
      const response = `✅ 已记录请假信息\n时间: ${new Date(record.timestamp).toLocaleString('zh-CN')}\n原因: ${record.reason}\nQuiz: ${record.quiz}`;
      await reply(response);

      return {
        success: true,
        record: record
      };
    } catch (err) {
      console.error('执行记录失败:', err);
      await reply('❌ 记录失败: ' + err.message);
      return { success: false, error: err.message };
    }
  },

  /**
   * 技能元信息
   */
  get meta() {
    return {
      name: 'attendance-tracker',
      description: '考勤记录技能，使用 /record {原因} {quiz} 记录请假',
      version: '1.0.0',
      author: 'eason'
    };
  },

  /**
   * 可选：提供管理接口（如需额外功能）
   */
  api: {
    /**
     * 获取所有记录（供其他技能或调试使用）
     */
    getAllRecords() {
      return loadRecords();
    },

    /**
     * 按时间范围查询
     */
    getRecordsByDateRange(startDate, endDate) {
      const records = loadRecords();
      return records.filter(r => {
        const time = new Date(r.timestamp);
        return time >= startDate && time <= endDate;
      });
    }
  }
};