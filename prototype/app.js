(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const inputs = {
    room: $("#room-temp"), target: $("#target-temp"), outside: $("#outside-temp"),
    insulation: $("#insulation"), hours: $("#hours")
  };
  const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
  const round = (n) => Math.round(n * 10) / 10;

  function updateLabels() {
    $("#room-value").textContent = `${inputs.room.value}°C`;
    $("#target-value").textContent = `${inputs.target.value}°C`;
    $("#outside-value").textContent = `${inputs.outside.value}°C`;
    $("#insulation-value").textContent = (Number(inputs.insulation.value) / 100).toFixed(2);
  }

  // Educational toy model only. It simulates a bounded setpoint response;
  // it does not send commands to an HVAC device or alter real-world conditions.
  function simulate() {
    const hours = Number(inputs.hours.value);
    const target = Number(inputs.target.value);
    const outside = Number(inputs.outside.value);
    const insulation = Number(inputs.insulation.value) / 100;
    let temperature = Number(inputs.room.value);
    const series = [{ hour: 0, temperature }];

    for (let hour = 1; hour <= hours; hour += 1) {
      const passiveChange = (outside - temperature) * insulation;
      const setpointAdjustment = clamp((target - temperature) * 0.22, -0.8, 0.8);
      temperature = round(clamp(temperature + passiveChange + setpointAdjustment, -10, 50));
      series.push({ hour, temperature });
    }

    render(series, target);
    const final = series[series.length - 1].temperature;
    const gap = round(Math.abs(target - final));
    $("#final-temp").textContent = `${final.toFixed(1)}°C`;
    $("#target-gap").textContent = `${gap.toFixed(1)}°C`;
    $("#result-state").textContent = gap < 1 ? "接近設定值" : "情境結果";
    $("#state-note").textContent = "僅為模型計算，沒有控制設備";
    $("#status").textContent = `完成 ${hours} 小時模擬：室內 ${inputs.room.value}°C、假設室外 ${outside}°C、目標 ${target}°C。這不是實際預報或控制結果。`;
  }

  function render(series, target) {
    const chart = $("#chart");
    const values = [...series.map((item) => item.temperature), target];
    const min = Math.floor(Math.min(...values) - 2);
    const max = Math.ceil(Math.max(...values) + 2);
    const range = Math.max(1, max - min);
    chart.replaceChildren(...series.map((item) => {
      const column = document.createElement("div");
      column.className = "point";
      const value = document.createElement("strong");
      value.textContent = `${item.temperature.toFixed(1)}°`;
      const track = document.createElement("div");
      track.className = "track";
      const bar = document.createElement("span");
      bar.style.height = `${Math.max(4, ((item.temperature - min) / range) * 100)}%`;
      track.append(bar);
      const label = document.createElement("small");
      label.textContent = item.hour === 0 ? "現在" : `${item.hour}h`;
      column.append(value, track, label);
      return column;
    }));
    chart.setAttribute("aria-label", `溫度由 ${series[0].temperature.toFixed(1)} 度模擬至 ${series.at(-1).temperature.toFixed(1)} 度，目標 ${target} 度`);
  }

  Object.values(inputs).forEach((input) => input.addEventListener("input", updateLabels));
  $("#run").addEventListener("click", simulate);
  updateLabels();
  simulate();
})();
