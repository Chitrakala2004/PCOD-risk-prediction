let chart;

function predict() {

  const data = {
    age: document.getElementById("age").value,
    height: document.getElementById("height").value,
    weight: document.getElementById("weight").value,
    cycle: document.getElementById("cycle").value,
    cycle_length: document.getElementById("cycle_length").value,
    weight_gain: document.getElementById("weight_gain").value,
    hair_growth: document.getElementById("hair_growth").value,
    skin_darkening: document.getElementById("skin_darkening").value,
    hair_loss: document.getElementById("hair_loss").value,
    pimples: document.getElementById("pimples").value,
    fast_food: document.getElementById("fast_food").value,
    exercise: document.getElementById("exercise").value
  };

  for (let key in data) {
    if (data[key] === "" || data[key] === null || data[key] === undefined) {
      alert("Please fill in all health details.");
      return;
    }
  }

  fetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  })
  .then(res => {
    if (!res.ok) {
        throw new Error("Server responded with status " + res.status);
    }
    return res.json();
  })
  .then(result => {
    if (result.error) {
      alert("Prediction error: " + result.error);
      return;
    }

    document.getElementById("bmiValue").innerText = result.bmi;

    let badgeColor = "#4CAF50"; // default low
    if (result.risk_percent >= 30 && result.risk_percent < 60) badgeColor = "#FF9800";
    else if (result.risk_percent >= 60) badgeColor = "#F44336";

    document.getElementById("riskText").innerHTML =
      `Risk: ${result.risk_percent}% <span style="background-color: ${badgeColor}; color: white; padding: 3px 8px; border-radius: 5px;">${result.risk_level}</span>`;
    
    document.getElementById("riskExplanation").innerText = result.explanation;

    showChart(result.risk_percent);
    
    // Show Action Buttons
    document.getElementById("actionButtons").style.display = "flex";
    if (result.risk_level === "High") {
        document.getElementById("gynacButton").style.display = "inline-block";
    } else {
        document.getElementById("gynacButton").style.display = "none";
    }
  })
  .catch(err => {
    console.error(err);
    alert("Prediction failed");
  });
}

function showChart(risk) {

  let color = "#4CAF50"; // green

  if (risk >= 30 && risk < 60) {
    color = "#FF9800"; // orange
  } else if (risk >= 60) {
    color = "#F44336"; // red
  }

  const ctx = document.getElementById("riskChart").getContext("2d");

  if (chart) chart.destroy();

  // Ensure minimum visibility for very low percentages (e.g. 0.14%)
  let visualRisk = risk < 2 ? 2 : risk;

  chart = new Chart(ctx, {
    type: "doughnut",
    data: {
      datasets: [{
        data: [visualRisk, 100 - visualRisk],
        backgroundColor: [color, "#e0e0e0"],
        borderWidth: 0,
        borderRadius: 15
      }]
    },
    options: {
      rotation: -90,
      circumference: 180,
      cutout: "75%",
      plugins: { 
        legend: { display: false },
        tooltip: { enabled: false }
      },
      animation: {
        animateRotate: true,
        animateScale: true
      }
    }
  });
}
