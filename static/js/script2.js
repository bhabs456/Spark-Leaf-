// Pie Chart
let salaryChart;

async function loadSalaryChart() {
  try {
    const res = await fetch("/salary_data");
    const data = await res.json();

    const departments = Object.keys(data);
    const salaries = departments.map((dep) => data[dep].total_salary);
    const counts = departments.map((dep) => data[dep].employee_count);

    const totalSalary = salaries.reduce((a, b) => a + b, 0);

    // Generate dynamic legend
    const legendContainer = document.getElementById("legendContainer");
    legendContainer.innerHTML = "";

    // Example gradient colors per dept
    const colors = [
      ["#ff9ebf", "#ff80ab"],
      ["#7ec8e3", "#64b5f6"],
      ["#ffd54f", "#ffca28"],
      ["#a78bfa", "#9333ea"],
      ["#ffa07a", "#ff8c69"],
    ];

    const backgroundColors = [];

    departments.forEach((dep, idx) => {
      // create gradient for pie chart
      const canvas = document.getElementById("salaryChart");
      const ctx = canvas.getContext("2d");
      const grad = ctx.createLinearGradient(0, 0, canvas.width, canvas.height);
      const colorPair = colors[idx % colors.length];
      grad.addColorStop(0, colorPair[0]);
      grad.addColorStop(1, colorPair[1]);
      backgroundColors.push(grad);

      // create legend item
      const legendItem = document.createElement("div");
      legendItem.className = "legend-item";
      legendItem.innerHTML = `
        <div class="legend-color" style="background: ${colorPair[0]};"></div>
        <div class="legend-details">
          <div class="legend-label">${dep}</div>
          <div class="legend-value">${
            counts[idx]
          } employees · <span class="legend-percentage">${(
        (salaries[idx] / totalSalary) *
        100
      ).toFixed(0)}%</span></div>
        </div>
      `;
      legendContainer.appendChild(legendItem);
    });

    const ctx = document.getElementById("salaryChart").getContext("2d");

    if (salaryChart) {
      salaryChart.data.labels = departments;
      salaryChart.data.datasets[0].data = salaries;
      salaryChart.data.datasets[0].backgroundColor = backgroundColors;
      salaryChart.update();
    } else {
      salaryChart = new Chart(ctx, {
        type: "pie",
        data: {
          labels: departments,
          datasets: [
            {
              label: "Total Salary",
              data: salaries,
              backgroundColor: backgroundColors,
              borderWidth: 1,
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            legend: { display: false }, // custom legend
            tooltip: {
              callbacks: {
                label: function (context) {
                  const val = context.raw;
                  if (val >= 1e7) return `₹${(val / 1e7).toFixed(1)}Cr`;
                  if (val >= 1e5) return `₹${(val / 1e5).toFixed(1)}L`;
                  if (val >= 1e3) return `₹${(val / 1e3).toFixed(1)}K`;
                  return `₹${val}`;
                },
              },
            },
          },
          hover: { mode: null }, // disable slice hover effect
        },
      });
    }
  } catch (err) {
    console.error("Failed to load salary chart:", err);
  }
}

loadSalaryChart();
document.addEventListener("DOMContentLoaded", loadSalaryChart);