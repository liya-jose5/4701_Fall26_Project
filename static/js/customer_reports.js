document.addEventListener("DOMContentLoaded", function () {

    // FLASK DATA
    const reportData = window.customerReportData;
    // =================================
    // GRAPH 1: CUSTOMER DISTRIBUTION
    // =================================
    const regularCustomers = reportData.regularCustomers;
    const infrequentCustomers = reportData.infrequentCustomers;
    const totalCustomers =
        regularCustomers + infrequentCustomers;

    new Chart(document.getElementById("customerTypeChart"), {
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

                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const value = context.raw;

                            const percentage = totalCustomers > 0
                                ? ((value / totalCustomers) * 100).toFixed(1)
                                : 0;

                            return context.label + ": " +
                                value + " (" + percentage + "%)";
                        }
                    }
                }
            }
        }
    });


    // =================================
    // GRAPH 2: MONTHLY ACTIVITY
    // =================================

    const monthlyOrders = reportData.monthlyOrders;
    const monthlyReturns = reportData.monthlyReturns;

    new Chart(document.getElementById("monthlyActivityChart"), {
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
                }
            }
        }
    });


    // =================================
    // GRAPH 3: BILLING BY CUSTOMER TYPE
    // =================================

    const regularBilling = reportData.regularBilling;
    const infrequentBilling = reportData.infrequentBilling;

    new Chart(document.getElementById("billingChart"), {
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
                            return "$" + value;
                        }
                    }
                }
            },

            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });


    // =================================
    // INDIVIDUAL COLUMN FILTERING
    // =================================

    const filterInputs =
        document.querySelectorAll(".column-filter");

    const customerTable =
        document.getElementById("customerTable");

    const customerRows =
        customerTable.querySelectorAll("tbody tr");

    function filterCustomers() {
        let visibleRows = 0;
        customerRows.forEach(row => {
            const cells = row.querySelectorAll("td");
            if (cells.length !== 13) {
                return;
            }
            let showRow = true;
            filterInputs.forEach(input => {
                const columnIndex =
                    parseInt(input.dataset.column);
                const filterValue =
                    input.value.trim().toLowerCase();
                if (!filterValue) {
                    return;
                }

                const cell = cells[columnIndex];
                const cellValue =
                    cell.textContent.trim().toLowerCase();

                // Customer type filter
                if (columnIndex === 8) {
                    if (!cellValue.includes(filterValue)) {
                        showRow = false;
                    }
                }

                // Date filter
                else if (columnIndex === 9) {
                    const dateValue =
                        cell.dataset.sortValue || "";
                    if (dateValue !== filterValue) {
                        showRow = false;
                    }
                }

                // Numeric filters
                else if ([10, 11, 12].includes(columnIndex)) {
                    const numericValue =
                        parseFloat(
                            cell.textContent.replace(/[$,]/g, "")
                        );
                    if (
                        Number.isNaN(numericValue) ||
                        numericValue !== Number(filterValue)
                    ) {
                        showRow = false;
                    }
                }

                // Text filters
                else {
                    if (!cellValue.includes(filterValue)) {
                        showRow = false;
                    }
                }
            });

            row.style.display = showRow ? "" : "none";

            if (showRow) {
                visibleRows++;
            }
        });

        document.getElementById("visibleCount").textContent =
            visibleRows;
    }


    // Apply filters whenever an input changes
    filterInputs.forEach(input => {
        input.addEventListener("input", filterCustomers);
        input.addEventListener("change", filterCustomers);
    });


    // =================================
    // CLEAR ALL FILTERS
    // =================================

    function resetFilters() {
        filterInputs.forEach(input => {
            input.value = "";
        });
        filterCustomers();
    }

    // Connect the Clear Filters button
    document.getElementById("clearFilters")
        .addEventListener("click", resetFilters);
});