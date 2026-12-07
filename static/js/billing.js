
document.addEventListener("DOMContentLoaded", function () {

    // =================================
    // CHECK CHART.JS AND FLASK DATA
    // =================================

    if (typeof Chart === "undefined") {
        console.error("Chart.js failed to load.");
        return;
    }

    const reportData = window.billingReportData;

    if (!reportData) {
        console.error("Billing report data is missing.");
        return;
    }

    console.log("Billing Report Data:", reportData);

    // Register Data Labels plugin if available
    const dataLabelsAvailable =
        typeof ChartDataLabels !== "undefined";

    if (dataLabelsAvailable) {
        Chart.register(ChartDataLabels);
    } else {
        console.warn(
            "ChartDataLabels plugin failed to load. Pie chart percentages will not display."
        );
    }


    // =================================
    // CONVERT VALUES TO NUMBERS
    // =================================

    const yearlyBilling = reportData.yearlyBilling || [];

    const regularBilling =
        Number(reportData.regularBilling) || 0;

    const infrequentBilling =
        Number(reportData.infrequentBilling) || 0;

    const totalBilling =
        Number(reportData.totalBilling) || 0;

    const totalReturns =
        Number(reportData.totalReturns) || 0;


    // =================================
    // GRAPH 1: YEARLY BILLING
    // =================================

    const yearlyCanvas =
        document.getElementById("yearlyBillingChart");

    if (yearlyCanvas) {

        new Chart(yearlyCanvas, {
            type: "bar",

            data: {
                labels: yearlyBilling.map(item => item.year),

                datasets: [{
                    label: "Total Billing ($)",

                    data: yearlyBilling.map(
                        item => Number(item.amount) || 0
                    ),

                    backgroundColor: "#3978c5",
                    borderRadius: 6
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,

                        ticks: {
                            callback: function(value) {
                                return "$" + Number(value).toLocaleString();
                            }
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    },
                    
                    datalabels: {
                        color: "#ffffff",  
                        font: {
                            
                            size: 20
                        }
                    },

                    tooltip: {
                        callbacks: {
                            label: function(context) {

                                const amount = Number(context.raw) || 0;

                                return "Billing: $" +
                                    amount.toLocaleString("en-US", {
                                        minimumFractionDigits: 2,
                                        maximumFractionDigits: 2
                                    });
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // GRAPH 2: BILLING BY CUSTOMER TYPE
    // =================================

    const billingTypeCanvas =
        document.getElementById("billingTypeChart");

    if (billingTypeCanvas) {

        new Chart(billingTypeCanvas, {
            type: "pie",

            data: {
                labels: [
                    "Regular Customers",
                    "Infrequent Customers"
                ],

                datasets: [{
                    data: [
                        regularBilling,
                        infrequentBilling
                    ],

                    backgroundColor: [
                        "#3978c5",
                        "#e8a23b"
                    ],

                    borderWidth: 2,
                    borderColor: "#ffffff"
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {

                    // Chart legend
                    legend: {
                        position: "bottom"
                    },

                    // Display percentages inside pie sections
                    ...(dataLabelsAvailable && {
                        datalabels: {

                            color: "#ffffff",

                            font: {
                                weight: "bold",
                                size: 14
                            },

                            formatter: function(value, context) {

                                const data =
                                    context.dataset.data.map(
                                        amount => Number(amount) || 0
                                    );

                                const total = data.reduce(
                                    (sum, amount) => sum + amount,
                                    0
                                );

                                // Hide labels when there is no billing
                                if (total <= 0 || Number(value) <= 0) {
                                    return "";
                                }

                                const percentage =
                                    (Number(value) / total) * 100;

                                return percentage.toFixed(1) + "%";
                            }
                        }
                    }),

                    // Tooltip showing dollar amount and percentage
                    tooltip: {
                        callbacks: {

                            label: function(context) {

                                const value =
                                    Number(context.raw) || 0;

                                const data =
                                    context.dataset.data.map(
                                        amount => Number(amount) || 0
                                    );

                                const total = data.reduce(
                                    (sum, amount) => sum + amount,
                                    0
                                );

                                const percentage = total > 0
                                    ? (value / total * 100).toFixed(1)
                                    : "0.0";

                                return `${context.label}: $${value.toFixed(2)} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // GRAPH 3: BILLING VS. RETURNS
    // =================================

    const orderReturnCanvas =
        document.getElementById("orderReturnChart");

    if (orderReturnCanvas) {

        new Chart(orderReturnCanvas, {
            type: "bar",

            data: {
                labels: [
                    "Billing Amount",
                    "Return Refunds"
                ],

                datasets: [{
                    label: "Amount ($)",

                    data: [
                        totalBilling,
                        totalReturns
                    ],

                    backgroundColor: [
                        "#3978c5",
                        "#e8a23b"
                    ],

                    borderRadius: 6
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,

                        ticks: {
                            callback: function(value) {
                                return "$" + Number(value).toLocaleString();
                            }
                        }
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    },

                    datalabels: {
                        color: "#ffffff",  
                        font: {
                            
                            size: 15
                        }
                    },

                    tooltip: {
                        callbacks: {
                            label: function(context) {

                                const amount =
                                    Number(context.raw) || 0;

                                return "Amount: $" +
                                    amount.toLocaleString("en-US", {
                                        minimumFractionDigits: 2,
                                        maximumFractionDigits: 2
                                    });
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // BILLING TABLE FILTERING
    // =================================

    const filterInputs =
        document.querySelectorAll(".billing-filter");

    const billingTable =
        document.getElementById("billingTable");

    if (billingTable) {

        const billingRows =
            billingTable.querySelectorAll("tbody tr");

        const visibleCount =
            document.getElementById("visibleCount");

        const totalCount =
            document.getElementById("totalCount");


        // =================================
        // APPLY FILTERS
        // =================================

        function filterBillingRecords() {

            let visibleRows = 0;

            billingRows.forEach(row => {

                const cells = row.querySelectorAll("td");

                // Skip empty-state rows
                if (cells.length !== 16) {
                    return;
                }

                let showRow = true;

                filterInputs.forEach(input => {

                    const columnIndex =
                        Number(input.dataset.column);

                    const filterValue =
                        input.value.trim().toLowerCase();

                    // Ignore empty filters
                    if (!filterValue) {
                        return;
                    }

                    // Check that the requested column exists
                    if (
                        !Number.isInteger(columnIndex) ||
                        columnIndex < 0 ||
                        columnIndex >= cells.length
                    ) {
                        return;
                    }

                    const cellValue =
                        cells[columnIndex].textContent
                            .trim()
                            .toLowerCase();

                    // Return status can contain multiple statuses
                    if (columnIndex === 15) {

                        const statuses = cellValue
                            .split(",")
                            .map(status => status.trim());

                        if (!statuses.includes(filterValue)) {
                            showRow = false;
                        }

                    } else {

                        // Exact matching for other filters
                        if (cellValue !== filterValue) {
                            showRow = false;
                        }
                    }

                });

                row.style.display = showRow ? "" : "none";

                if (showRow) {
                    visibleRows++;
                }

            });

            // Update visible billing count
            if (visibleCount) {
                visibleCount.textContent = visibleRows;
            }
        }


        // =================================
        // APPLY FILTERS BUTTON
        // =================================

        const applyButton =
            document.getElementById("applyFilters");

        if (applyButton) {

            applyButton.addEventListener("click", function(event) {

                event.preventDefault();

                filterBillingRecords();

            });
        }


        // =================================
        // CLEAR ALL FILTERS
        // =================================

        const clearButton =
            document.getElementById("clearFilters");

        if (clearButton) {

            clearButton.addEventListener("click", function(event) {

                event.preventDefault();

                // Reset all filter inputs
                filterInputs.forEach(input => {
                    input.value = "";
                });

                // Restore all billing records
                let restoredRows = 0;

                billingRows.forEach(row => {

                    const cells = row.querySelectorAll("td");

                    if (cells.length === 16) {

                        row.style.display = "";

                        restoredRows++;
                    }
                });

                // Reset visible count
                if (visibleCount) {

                    visibleCount.textContent =
                        totalCount
                            ? totalCount.textContent
                            : restoredRows;
                }

            });
        }
    }

});
