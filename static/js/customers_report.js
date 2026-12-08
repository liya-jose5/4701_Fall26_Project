document.addEventListener("DOMContentLoaded", function () {

    // =================================
    // CHECK CHART.JS AND FLASK DATA
    // =================================

    if (typeof Chart === "undefined") {
        console.error("Chart.js failed to load.");
        return;
    }

    const reportData = window.customerReportData;

    if (!reportData) {
        console.error("Customer report data is missing.");
        return;
    }

    console.log("Customer Report Data:", reportData);


    // =================================
    // REGISTER DATA LABELS PLUGIN
    // =================================

    const dataLabelsAvailable =
        typeof ChartDataLabels !== "undefined";

    if (dataLabelsAvailable) {
        Chart.register(ChartDataLabels);
    } else {
        console.warn(
            "ChartDataLabels plugin failed to load."
        );
    }


    // =================================
    // CONVERT VALUES TO NUMBERS
    // =================================

    const regularCustomers =
        Number(reportData.regularCustomers) || 0;

    const infrequentCustomers =
        Number(reportData.infrequentCustomers) || 0;

    const monthlyOrders =
        Number(reportData.monthlyOrders) || 0;

    const monthlyReturns =
        Number(reportData.monthlyReturns) || 0;

    const regularBilling =
        Number(reportData.regularBilling) || 0;

    const infrequentBilling =
        Number(reportData.infrequentBilling) || 0;


    // =================================
    // GRAPH 1: CUSTOMER DISTRIBUTION
    // =================================

    const customerTypeCanvas =
        document.getElementById("customerTypeChart");

    if (customerTypeCanvas) {

        new Chart(customerTypeCanvas, {

            type: "pie",

            data: {
                labels: [
                    "Regular Customers",
                    "Infrequent Customers"
                ],

                datasets: [{
                    data: [
                        regularCustomers,
                        infrequentCustomers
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

                                if (total <= 0 || Number(value) <= 0) {
                                    return "";
                                }

                                const percentage =
                                    (Number(value) / total) * 100;

                                return percentage.toFixed(1) + "%";
                            }
                        }
                    }),

                    // Tooltip with customer count and percentage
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
                                    ? ((value / total) * 100).toFixed(1)
                                    : "0.0";

                                return `${context.label}: ${value} (${percentage}%)`;
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // GRAPH 2: MONTHLY ACTIVITY
    // =================================

    const monthlyCanvas =
        document.getElementById("monthlyActivityChart");

    if (monthlyCanvas) {

        new Chart(monthlyCanvas, {

            type: "bar",

            data: {
                labels: ["Current Month"],

                datasets: [

                    {
                        label: "Orders",

                        data: [monthlyOrders],

                        backgroundColor: "#3978c5",
                        borderRadius: 6
                    },

                    {
                        label: "Returns",

                        data: [monthlyReturns],

                        backgroundColor: "#e8a23b",
                        borderRadius: 6
                    }

                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        beginAtZero: true,

                        ticks: {
                            precision: 0
                        }
                    }
                },

                plugins: {

                    legend: {
                        position: "bottom"
                    },

                    // Display values above bars
                    ...(dataLabelsAvailable && {
                        datalabels: {

                            color: "#172554",

                            anchor: "end",
                            align: "top",

                            font: {
                                weight: "bold",
                                size: 12
                            },

                            formatter: function(value) {
                                return Number(value).toLocaleString();
                            }
                        }
                    }),

                    tooltip: {
                        callbacks: {
                            label: function(context) {

                                return context.dataset.label + ": " +
                                    Number(context.raw).toLocaleString();
                            }
                        }
                    }
                }
            }
        });
    }


    // =================================
    // GRAPH 3: BILLING BY CUSTOMER TYPE
    // =================================

    const billingCanvas =
        document.getElementById("billingChart");

    if (billingCanvas) {

        new Chart(billingCanvas, {

            type: "bar",

            data: {
                labels: [
                    "Regular Customers",
                    "Infrequent Customers"
                ],

                datasets: [{
                    label: "Total Billing ($)",

                    data: [
                        regularBilling,
                        infrequentBilling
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
                                return "$" +
                                    Number(value).toLocaleString();
                            }
                        }
                    }
                },

                plugins: {

                    legend: {
                        display: false
                    },

                    // Display dollar amounts above bars
                    ...(dataLabelsAvailable && {
                        datalabels: {

                            color: "#172554",

                            anchor: "end",
                            align: "top",

                            font: {
                                weight: "bold",
                                size: 12
                            },

                            formatter: function(value) {

                                return "$" +
                                    Number(value).toLocaleString(
                                        "en-US",
                                        {
                                            minimumFractionDigits: 2,
                                            maximumFractionDigits: 2
                                        }
                                    );
                            }
                        }
                    }),

                    tooltip: {
                        callbacks: {
                            label: function(context) {

                                const amount =
                                    Number(context.raw) || 0;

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
    // CUSTOMER TABLE FILTERING
    // =================================

    const filterInputs =
        document.querySelectorAll(".column-filter");

    const customerTable =
        document.getElementById("customerTable");

    if (customerTable) {

        const customerRows =
            customerTable.querySelectorAll("tbody tr");

        const visibleCount =
            document.getElementById("visibleCount");

        const totalCount =
            document.getElementById("totalCount");


        // =================================
        // APPLY CUSTOMER FILTERS
        // =================================

        function filterCustomers() {

            let visibleRows = 0;

            customerRows.forEach(row => {

                const cells = row.querySelectorAll("td");

                // Skip empty-state rows
                if (cells.length !== 13) {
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

                    // Validate the selected column
                    if (
                        !Number.isInteger(columnIndex) ||
                        columnIndex < 0 ||
                        columnIndex >= cells.length
                    ) {
                        return;
                    }

                    const cell = cells[columnIndex];

                    const cellValue =
                        cell.textContent.trim().toLowerCase();


                    // CUSTOMER TYPE: COLUMN 8
                    if (columnIndex === 8) {

                        if (cellValue !== filterValue) {
                            showRow = false;
                        }
                    }


                    // NUMBER OF ORDERS: COLUMN 10
                    else if (columnIndex === 10) {

                        const numericValue = Number(
                            cell.dataset.filterValue ??
                            cell.textContent.trim()
                        );

                        if (
                            Number.isNaN(numericValue) ||
                            numericValue !== Number(filterValue)
                        ) {
                            showRow = false;
                        }
                    }


                    // NUMBER OF RETURNS: COLUMN 11
                    else if (columnIndex === 11) {

                        const numericValue = Number(
                            cell.dataset.filterValue ??
                            cell.textContent.trim()
                        );

                        if (
                            Number.isNaN(numericValue) ||
                            numericValue !== Number(filterValue)
                        ) {
                            showRow = false;
                        }
                    }


                    // TOTAL BILLING: COLUMN 12
                    else if (columnIndex === 12) {

                        const numericValue = Number(
                            cell.dataset.filterValue ??
                            cell.textContent.replace(/[$,]/g, "").trim()
                        );

                        if (
                            Number.isNaN(numericValue) ||
                            numericValue !== Number(filterValue)
                        ) {
                            showRow = false;
                        }
                    }

                });


                // Show or hide customer row
                row.style.display = showRow ? "" : "none";

                if (showRow) {
                    visibleRows++;
                }

            });


            // Update visible customer count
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

                filterCustomers();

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


                // Restore all customer records
                let restoredRows = 0;

                customerRows.forEach(row => {

                    const cells = row.querySelectorAll("td");

                    if (cells.length === 13) {

                        row.style.display = "";

                        restoredRows++;
                    }
                });


                // Reset visible customer count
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
