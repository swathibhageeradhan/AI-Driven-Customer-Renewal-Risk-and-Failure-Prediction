/* ==========================================================================
   Chart.js Initialization for Customer Renewal Risk Dashboard
   ========================================================================== */

document.addEventListener('DOMContentLoaded', function () {
  if (typeof dashboardChartsData === 'undefined') {
    console.warn('dashboardChartsData is not defined.');
    return;
  }

  const chartData = dashboardChartsData;

  // Chart defaults for modern look
  Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif";
  Chart.defaults.color = '#64748b';
  Chart.defaults.plugins.tooltip.padding = 12;
  Chart.defaults.plugins.tooltip.cornerRadius = 8;

  // --------------------------------------------------------------------------
  // 1. Renewal Status Distribution (Pie Chart)
  // --------------------------------------------------------------------------
  const statusPieCtx = document.getElementById('renewalStatusPieChart');
  if (statusPieCtx && chartData.status_distribution) {
    new Chart(statusPieCtx, {
      type: 'pie',
      data: {
        labels: chartData.status_distribution.labels,
        datasets: [{
          data: chartData.status_distribution.data,
          backgroundColor: ['#10b981', '#ef4444'],
          hoverBackgroundColor: ['#059669', '#dc2626'],
          borderWidth: 2,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'bottom',
            labels: {
              boxWidth: 14,
              padding: 18,
              font: { weight: '600', size: 12 }
            }
          },
          tooltip: {
            callbacks: {
              label: function (context) {
                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                const value = context.parsed;
                const pct = ((value / total) * 100).toFixed(2);
                return ` ${context.label}: ${value.toLocaleString()} (${pct}%)`;
              }
            }
          }
        }
      }
    });
  }

  // --------------------------------------------------------------------------
  // 2. Customer Renewal Failure (Bar Chart)
  // --------------------------------------------------------------------------
  const failureBarCtx = document.getElementById('renewalFailureBarChart');
  if (failureBarCtx && chartData.status_distribution) {
    new Chart(failureBarCtx, {
      type: 'bar',
      data: {
        labels: ['Renewed Successfully (0)', 'Failed / Risk (1)'],
        datasets: [{
          label: 'Customer Count',
          data: chartData.status_distribution.data,
          backgroundColor: ['rgba(16, 185, 129, 0.85)', 'rgba(239, 68, 68, 0.85)'],
          borderColor: ['#10b981', '#ef4444'],
          borderWidth: 1.5,
          borderRadius: 8
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: '#f1f5f9' },
            ticks: {
              callback: function (val) {
                return (val / 1000).toFixed(0) + 'k';
              }
            }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  }

  // --------------------------------------------------------------------------
  // 3. Contract Value Distribution (Histogram)
  // --------------------------------------------------------------------------
  const cvHistCtx = document.getElementById('contractValueHistChart');
  if (cvHistCtx && chartData.contract_value_hist) {
    new Chart(cvHistCtx, {
      type: 'bar',
      data: {
        labels: chartData.contract_value_hist.labels,
        datasets: [{
          label: 'Number of Contracts',
          data: chartData.contract_value_hist.counts,
          backgroundColor: 'rgba(99, 102, 241, 0.8)',
          borderColor: '#6366f1',
          borderWidth: 1,
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function (context) {
                return ` Contracts: ${context.parsed.y.toLocaleString()}`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: '#f1f5f9' },
            ticks: {
              callback: function (val) {
                return (val / 1000).toFixed(0) + 'k';
              }
            }
          },
          x: {
            grid: { display: false },
            ticks: { maxRotation: 45, minRotation: 0 }
          }
        }
      }
    });
  }

  // --------------------------------------------------------------------------
  // 4. Customer Satisfaction Distribution
  // --------------------------------------------------------------------------
  const satCtx = document.getElementById('satisfactionDistChart');
  if (satCtx && chartData.satisfaction_dist) {
    new Chart(satCtx, {
      type: 'bar',
      data: {
        labels: chartData.satisfaction_dist.labels,
        datasets: [{
          label: 'Customer Count',
          data: chartData.satisfaction_dist.counts,
          backgroundColor: 'rgba(14, 165, 233, 0.8)',
          borderColor: '#0284c7',
          borderWidth: 1,
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function (context) {
                return ` Customers: ${context.parsed.y.toLocaleString()}`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: '#f1f5f9' },
            ticks: {
              callback: function (val) {
                return (val / 1000).toFixed(0) + 'k';
              }
            }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  }

  // --------------------------------------------------------------------------
  // 5. Renewal Failure by Contract Type
  // --------------------------------------------------------------------------
  const ctRiskCtx = document.getElementById('contractTypeRiskChart');
  if (ctRiskCtx && chartData.contract_type_risk) {
    new Chart(ctRiskCtx, {
      type: 'bar',
      data: {
        labels: chartData.contract_type_risk.categories,
        datasets: [
          {
            label: 'Renewed Successfully',
            data: chartData.contract_type_risk.renewed,
            backgroundColor: 'rgba(16, 185, 129, 0.85)',
            borderColor: '#10b981',
            borderWidth: 1,
            borderRadius: 6
          },
          {
            label: 'Renewal Failed',
            data: chartData.contract_type_risk.failed,
            backgroundColor: 'rgba(239, 68, 68, 0.85)',
            borderColor: '#ef4444',
            borderWidth: 1,
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
            labels: { font: { weight: '600' } }
          },
          tooltip: {
            callbacks: {
              afterLabel: function (context) {
                const catIdx = context.dataIndex;
                const failureRate = chartData.contract_type_risk.failure_rate[catIdx];
                return ` Failure Rate: ${failureRate}%`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            grid: { color: '#f1f5f9' },
            ticks: {
              callback: function (val) {
                return (val / 1000).toFixed(0) + 'k';
              }
            }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  }

  // --------------------------------------------------------------------------
  // 6. Model Performance Comparison
  // --------------------------------------------------------------------------
  const modelCompCtx = document.getElementById('modelComparisonChart');
  if (modelCompCtx && chartData.model_comparison) {
    const comp = chartData.model_comparison;
    new Chart(modelCompCtx, {
      type: 'bar',
      data: {
        labels: ['Accuracy (%)', 'Precision (%)', 'Recall (%)', 'F1 Score (%)'],
        datasets: [
          {
            label: comp.models[0],
            data: [comp.accuracy[0], comp.precision[0], comp.recall[0], comp.f1_score[0]],
            backgroundColor: 'rgba(37, 99, 235, 0.85)',
            borderColor: '#2563eb',
            borderWidth: 1,
            borderRadius: 6
          },
          {
            label: comp.models[1],
            data: [comp.accuracy[1], comp.precision[1], comp.recall[1], comp.f1_score[1]],
            backgroundColor: 'rgba(124, 58, 237, 0.85)',
            borderColor: '#7c3aed',
            borderWidth: 1,
            borderRadius: 6
          },
          {
            label: comp.models[2],
            data: [comp.accuracy[2], comp.precision[2], comp.recall[2], comp.f1_score[2]],
            backgroundColor: 'rgba(245, 158, 11, 0.85)',
            borderColor: '#f59e0b',
            borderWidth: 1,
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'top',
            labels: { font: { weight: '600' } }
          },
          tooltip: {
            callbacks: {
              label: function (context) {
                return ` ${context.dataset.label}: ${context.parsed.y}%`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 100,
            grid: { color: '#f1f5f9' },
            ticks: {
              callback: function (val) {
                return val + '%';
              }
            }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  }
});
