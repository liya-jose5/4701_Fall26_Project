document.addEventListener("DOMContentLoaded", function () {

    const config = document.getElementById("inventoryConfig");

    if (!config) {
        console.error("Inventory configuration was not found.");
        return;
    }

    const capacityUrl = config.dataset.capacityUrl;
    const rerouteUrl = config.dataset.rerouteUrl;

    const packageSelect = document.getElementById("packageSelect");
    const destinationSelect = document.getElementById("destinationSelect");
    const rerouteButton = document.getElementById("rerouteButton");

    const warehouseFilter = document.getElementById("warehouseFilter");
    const packageSearch = document.getElementById("packageSearch");
    const clearFiltersButton = document.getElementById("clearInventoryFilters");

    const inventoryTable = document.getElementById("inventoryTable");

    // =========================================
    // MESSAGE DISPLAY
    // =========================================
    function showMessage(message, success = true) {

        let messageBox = document.getElementById("inventoryMessage");

        if (!messageBox) {
            messageBox = document.createElement("div");
            messageBox.id = "inventoryMessage";

            const container = document.querySelector(".inventory-container");
            container.prepend(messageBox);
        }

        messageBox.textContent = message;

        messageBox.style.padding = "12px 15px";
        messageBox.style.marginBottom = "18px";
        messageBox.style.borderRadius = "6px";
        messageBox.style.fontSize = "13px";

        messageBox.style.background = success ? "#dcfce7" : "#fee2e2";
        messageBox.style.color = success ? "#166534" : "#991b1b";
        messageBox.style.border = success
            ? "1px solid #86efac"
            : "1px solid #fca5a5";

        messageBox.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    }


    // =========================================
    // FETCH HELPER
    // =========================================
    async function sendRequest(url, data) {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.message || "The request failed.");
        }

        return result;
    }


    // =========================================
    // UPDATE WAREHOUSE CAPACITY
    // =========================================
    document.querySelectorAll(".update-capacity-btn").forEach(button => {
        button.addEventListener("click", async function () {

            const warehouseId = this.dataset.warehouseId;

            const capacityInput = document.getElementById(
                `capacity-${warehouseId}`
            );

            const newCapacity = Number(capacityInput.value);

            if (!Number.isInteger(newCapacity) || newCapacity < 1) {
                showMessage("Enter a valid capacity greater than zero.", false);
                return;
            }

            const originalText = this.textContent;

            this.disabled = true;
            this.textContent = "Updating...";

            try {

                const result = await sendRequest(capacityUrl, {
                    warehouse_id: warehouseId,
                    capacity: newCapacity
                });

                // Update the corresponding warehouse card.
                const card = document.querySelector(
                    `.warehouse-card[data-warehouse-id="${warehouseId}"]`
                );

                if (card) {

                    card.querySelector(".capacity-value").textContent =
                        result.capacity;

                    card.querySelector(".packages-held").textContent =
                        result.packages_held;

                    card.querySelector(".free-space").textContent =
                        result.free_space;

                    capacityInput.min = result.packages_held;
                    capacityInput.value = result.capacity;

                    const percentage = result.capacity > 0
                        ? (result.packages_held / result.capacity) * 100
                        : 0;

                    card.querySelector(".progress-fill").style.width =
                        `${Math.min(percentage, 100)}%`;

                    card.querySelector(".capacity-progress span").textContent =
                        `${Math.round(percentage)}% occupied`;
                }

                updateSummaryCards();

                updateDestinationOptions();

                showMessage(result.message, true);

            } catch (error) {

                showMessage(error.message, false);

            } finally {

                this.disabled = false;
                this.textContent = originalText;

            }
        });
    });


    // =========================================
    // REROUTE PACKAGE
    // =========================================
    if (rerouteButton) {
        rerouteButton.addEventListener("click", async function () {

            const packageId = packageSelect.value;
            const destinationId = destinationSelect.value;

            if (!packageId) {
                showMessage("Please select a package.", false);
                return;
            }

            if (!destinationId) {
                showMessage("Please select a destination warehouse.", false);
                return;
            }

            const selectedPackage = packageSelect.selectedOptions[0];

            const sourceId = selectedPackage.dataset.warehouseId;

            if (sourceId === destinationId) {
                showMessage(
                    "The destination must be different from the current warehouse.",
                    false
                );
                return;
            }

            const originalText = this.textContent;

            this.disabled = true;
            this.textContent = "Rerouting...";

            try {

                const result = await sendRequest(rerouteUrl, {
                    package_id: packageId,
                    destination_id: destinationId
                });

                showMessage(result.message, true);

                // Reload the inventory from the database-backed page.
                // This ensures the displayed data matches Oracle.
                window.location.reload();

            } catch (error) {

                showMessage(error.message, false);

            } finally {

                this.disabled = false;
                this.textContent = originalText;

            }
        });
    }


    // =========================================
    // INVENTORY FILTERING
    // =========================================
    function filterInventory() {
        const selectedWarehouse = warehouseFilter.value;
        const searchValue = packageSearch.value.trim().toLowerCase();

        const rows = inventoryTable.querySelectorAll("tbody tr");

        let visibleCount = 0;

        rows.forEach(row => {
            // Skip the empty-state row.
            if (row.classList.contains("empty-row")) {
                return;
            }

            const rowWarehouse = row.dataset.warehouseId || "";
            const packageId = row.dataset.packageId || "";
            const orderId = row.dataset.orderId || "";

            const warehouseMatches =
                !selectedWarehouse || rowWarehouse === selectedWarehouse;

            const searchMatches =
                !searchValue ||
                packageId.toLowerCase().includes(searchValue) ||
                orderId.toLowerCase().includes(searchValue);

            const visible = warehouseMatches && searchMatches;

            row.style.display = visible ? "" : "none";

            if (visible) {
                visibleCount++;
            }
        });

        document.getElementById("visibleCount").textContent = visibleCount;
    }

    warehouseFilter.addEventListener("change", filterInventory);
    packageSearch.addEventListener("input", filterInventory);

    clearFiltersButton.addEventListener("click", function () {

        warehouseFilter.value = "";
        packageSearch.value = "";

        filterInventory();
    });


    // =========================================
    // UPDATE SUMMARY CARDS
    // =========================================
    function updateSummaryCards() {
        const cards = document.querySelectorAll(".warehouse-card");

        let totalPackages = 0;
        let totalAvailable = 0;

        cards.forEach(card => {

            totalPackages += Number(
                card.querySelector(".packages-held").textContent
            );

            totalAvailable += Number(
                card.querySelector(".free-space").textContent
            );
        });

        document.getElementById("totalPackages").textContent =
            totalPackages;

        document.getElementById("totalAvailable").textContent =
            totalAvailable;
    }


    // =========================================
    // UPDATE REROUTING DESTINATION OPTIONS
    // =========================================
    function updateDestinationOptions() {
        destinationSelect.querySelectorAll("option").forEach(option => {

            if (!option.value) {
                return;
            }

            const warehouseId = option.value;

            const card = document.querySelector(
                `.warehouse-card[data-warehouse-id="${warehouseId}"]`
            );

            if (!card) {
                return;
            }

            const freeSpace = Number(
                card.querySelector(".free-space").textContent
            );

            const warehouseName = card.querySelector("h3").textContent;

            option.dataset.freeSpace = freeSpace;

            option.textContent =
                `${warehouseName} (${freeSpace} spaces available)`;

            option.disabled = freeSpace <= 0;
        });
    }
    updateDestinationOptions();
});
