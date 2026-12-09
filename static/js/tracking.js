document.addEventListener("DOMContentLoaded", function () {
    // =========================================
    // ELEMENT REFERENCES
    // =========================================
    const config = document.getElementById("trackingConfig");

    const searchUrl = config?.dataset.searchUrl;

    const packageInput = document.getElementById("packageIdSearch");
    const searchButton = document.getElementById("searchTrackingButton");
    const searchButtonText = searchButton?.querySelector(".search-button-text");
    const searchSpinner = searchButton?.querySelector(".search-spinner");

    const searchMessage = document.getElementById("searchMessage");
    const trackingResults = document.getElementById("trackingResults");
    const trackingTimeline = document.getElementById("trackingTimeline");

    const resultPackageId = document.getElementById("resultPackageId");
    const resultOrderId = document.getElementById("resultOrderId");
    const resultStatus = document.getElementById("resultStatus");
    const resultOrderDate = document.getElementById("resultOrderDate");
    const resultDeliveryDate = document.getElementById("resultDeliveryDate");
    const resultPreviousLocation = document.getElementById("resultPreviousLocation");
    const resultCurrentLocation = document.getElementById("resultCurrentLocation");
    const resultNextLocation = document.getElementById("resultNextLocation");

    const trackingEventCount = document.getElementById("trackingEventCount");

    // =========================================
    // VALIDATE PAGE CONFIGURATION
    // =========================================

    if (
        !config ||
        !searchUrl ||
        !packageInput ||
        !searchButton ||
        !trackingResults ||
        !trackingTimeline
    ) {
        console.error("Tracking page configuration is incomplete.");
        return;
    }

    // =========================================
    // FORMAT PACKAGE NUMBER
    // =========================================

    function formatPackageNumber(packageId) {
        return "PKG" + String(packageId).padStart(6, "0");
    }

    // =========================================
    // FORMAT EVENT STATUS
    // =========================================

    function formatStatus(status) {
        if (!status) {
            return "Unknown";
        }

        return String(status)
            .replaceAll("_", " ")
            .toLowerCase()
            .replace(/\b\w/g, character => character.toUpperCase());
    }

    // =========================================
    // UPDATE STATUS BADGE
    // =========================================

    function updateStatusBadge(element, status) {

        const normalizedStatus = String(status || "")
            .toLowerCase()
            .replaceAll("_", "-");

        element.textContent = formatStatus(status);

        element.className = "status-badge";

        if (normalizedStatus) {
            element.classList.add(normalizedStatus);
        }
    }

    // =========================================
    // DISPLAY SEARCH MESSAGE
    // =========================================

    function showMessage(message, type) {

        searchMessage.textContent = message;
        searchMessage.className = `search-message ${type}`;
        searchMessage.hidden = false;
    }

    function clearMessage() {

        searchMessage.textContent = "";
        searchMessage.className = "search-message";
        searchMessage.hidden = true;
    }

    // =========================================
    // SEARCH BUTTON LOADING STATE
    // =========================================

    function setLoading(isLoading) {

        searchButton.disabled = isLoading;

        if (searchButtonText) {
            searchButtonText.textContent = isLoading
                ? "Searching..."
                : "Search Package";
        }

        if (searchSpinner) {
            searchSpinner.hidden = !isLoading;
        }
    }

    // =========================================
    // SEARCH PACKAGE TRACKING
    // =========================================

    async function searchTracking(packageId) {

        const numericPackageId = Number(packageId);

        if (
            !Number.isSafeInteger(numericPackageId) ||
            numericPackageId < 1
        ) {
            showMessage("Please enter a valid numeric package ID.", "error");
            trackingResults.hidden = true;
            return;
        }

        clearMessage();
        setLoading(true);

        try {

            const response = await fetch(searchUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                credentials: "same-origin",
                body: JSON.stringify({
                    package_id: numericPackageId
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {

                trackingResults.hidden = true;

                showMessage(
                    data.message || "Unable to find this package.",
                    "error"
                );

                return;
            }

            displayTrackingResults(data);

            showMessage(
                "Package tracking information loaded successfully.",
                "success"
            );

            trackingResults.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        } catch (error) {

            console.error("Tracking search failed:", error);

            trackingResults.hidden = true;

            showMessage(
                "A connection error occurred. Please try again.",
                "error"
            );

        } finally {

            setLoading(false);
        }
    }

    // =========================================
    // DISPLAY TRACKING SUMMARY
    // =========================================

    function displayTrackingResults(data) {

        resultPackageId.textContent =
            formatPackageNumber(data.package_id);

        resultOrderId.textContent =
            data.order_id ?? "N/A";

        resultOrderDate.textContent =
            data.order_date || "N/A";

        resultDeliveryDate.textContent =
            data.delivery_date || "N/A";

        resultPreviousLocation.textContent =
            data.previous_location || "N/A";

        resultCurrentLocation.textContent =
            data.current_location || "N/A";

        resultNextLocation.textContent =
            data.next_location || "N/A";

        updateStatusBadge(resultStatus, data.status);

        displayTimeline(data.tracking_history || []);

        trackingResults.hidden = false;
    }

    // =========================================
    // DISPLAY TRACKING TIMELINE
    // =========================================

    function displayTimeline(events) {

        trackingTimeline.replaceChildren();

        trackingEventCount.textContent =
            `${events.length} ${events.length === 1 ? "Event" : "Events"}`;

        if (!events.length) {

            const emptyMessage = document.createElement("p");

            emptyMessage.className = "timeline-empty";
            emptyMessage.textContent =
                "No tracking events have been recorded.";

            trackingTimeline.appendChild(emptyMessage);

            return;
        }

        events.forEach(function (event) {
            const eventContainer = document.createElement("div");
            eventContainer.className = "timeline-event";

            // Marker and vertical line
            const markerColumn = document.createElement("div");
            markerColumn.className = "timeline-marker-column";

            const marker = document.createElement("span");
            marker.className = "timeline-marker";

            const line = document.createElement("span");
            line.className = "timeline-line";

            markerColumn.append(marker, line);

            // Event content
            const content = document.createElement("div");
            content.className = "timeline-content";

            const eventHeader = document.createElement("div");
            eventHeader.className = "timeline-event-header";

            const eventTitle = document.createElement("h4");
            eventTitle.textContent = formatStatus(event.status);

            const eventTime = document.createElement("time");
            eventTime.textContent = event.event_time || "N/A";

            eventHeader.append(eventTitle, eventTime);

            // Current location
            const currentLocation = document.createElement("p");
            currentLocation.className = "timeline-location";

            const currentLabel = document.createElement("strong");
            currentLabel.textContent = "Current location: ";

            currentLocation.append(
                currentLabel,
                document.createTextNode(event.current_location || "N/A")
            );

            // Next location
            const nextLocation = document.createElement("p");
            nextLocation.className = "timeline-location";

            const nextLabel = document.createElement("strong");
            nextLabel.textContent = "Next destination: ";

            nextLocation.append(
                nextLabel,
                document.createTextNode(event.next_location || "N/A")
            );

            content.append(
                eventHeader,
                currentLocation,
                nextLocation
            );

            // Optional warehouse information
            if (event.warehouse_id !== null &&
                event.warehouse_id !== undefined) {

                const warehouse = document.createElement("p");
                warehouse.className = "timeline-warehouse";

                warehouse.textContent =
                    `Warehouse ID: ${event.warehouse_id}`;

                content.appendChild(warehouse);
            }
            eventContainer.append(markerColumn, content);
            trackingTimeline.appendChild(eventContainer);
        });
    }

    // =========================================
    // SEARCH BUTTON
    // =========================================
    searchButton.addEventListener("click", function () {
        searchTracking(packageInput.value.trim());
    });

    // =========================================
    // ENTER KEY SEARCH
    // =========================================
    packageInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            event.preventDefault();
            searchTracking(packageInput.value.trim());
        }
    });

    // =========================================
    // VIEW HISTORY BUTTONS ON CURRENT ORDERS
    // =========================================
    document.querySelectorAll(".view-history-button").forEach(function (button) {
        button.addEventListener("click", function () {
            const packageId = button.dataset.packageId;
            packageInput.value = packageId;
            searchTracking(packageId);
        });
    });

});
