/**
 * Gemini_2.5 前端／介面端安全路線狀態輔助模組（Gemini_2.5.js）
 * 唯一分支：Lightning-Empire
 * 原則：僅處理去識別化安全狀態碼與介面提示，不存取或外傳司機原始 GPS 座標。
 */

export const GEMINI_2_5_CONFIG = Object.freeze({
  modelName: "Gemini_2.5",
  branch: "Lightning-Empire",
  allowedStates: Object.freeze([
    "SAFE_CLEAR",
    "CAUTION_TRAFFIC_OR_WEATHER",
    "AVOID_HIGH_RISK_ROUTE",
  ]),
});

const STATE_MESSAGES = Object.freeze({
  SAFE_CLEAR: "路線安全狀態正常：請維持穩健行車與安全車距。",
  CAUTION_TRAFFIC_OR_WEATHER: "路線提醒：前方路段有路況或天候變化，請減速留意。",
  AVOID_HIGH_RISK_ROUTE: "避險提示：建議改採低風險替代路線，避免高風險路段。",
});

/**
 * 依去識別化安全狀態碼回傳對應提示文字（預設安全避險提醒）。
 * @param {string} stateCode
 * @returns {{ modelName: string, branch: string, state: string, message: string }}
 */
export function buildGemini25RouteNotice(stateCode = "SAFE_CLEAR") {
  const normalizedState = GEMINI_2_5_CONFIG.allowedStates.includes(stateCode)
    ? stateCode
    : "AVOID_HIGH_RISK_ROUTE";

  return {
    modelName: GEMINI_2_5_CONFIG.modelName,
    branch: GEMINI_2_5_CONFIG.branch,
    state: normalizedState,
    message: STATE_MESSAGES[normalizedState],
  };
}
