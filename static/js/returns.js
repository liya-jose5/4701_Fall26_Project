document.addEventListener("DOMContentLoaded", function () {

    const returnsPage = document.querySelector(".returns-page");

    if (!returnsPage) {
        return;
    }

    const form = document.getElementById("returnForm");
    const orderSelect = document.getElementById("orderId");
    const orderDetails = document.getElementById("orderDetails");
    const submitButton = document.getElementById("submitReturnButton");
    const messageBox = document.getElementById("returnMessage");

    const submitUrl = returnsPage.dataset.submitUrl;

    // -----------------------------------------
    // LOAD ELIGIBLE ORDER DATA FROM FLASK
    // -----------------------------------------

    const ordersElement = document.getElementById("eligibleOrdersData");

    let eligibleOrders = [];

    try {
        eligibleOrders = JSON.parse(ordersElement.textContent);
    } catch (error) {
        console.error("Unable to read eligible order data:", error);
    }

    // -----------------------------------------
    // DISPLAY MESSAGE
    // -----------------------------------------

    function showMessage(message, type) {

        messageBox.textContent = message;

        messageBox.className = "alert alert-" + type;

        messageBox.hidden = false;

        messageBox.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }

    // -----------------------------------------
    // DISPLAY SELECTED ORDER DETAILS
    // -----------------------------------------

    if (orderSelect) {

        orderSelect.addEventListener("change", function () {

            const selectedOrderId = Number(this.value);

            const selectedOrder = eligibleOrders.find(function (order) {
                return Number(order.order_id) === selectedOrderId;
            });

            if (!selectedOrder) {
                orderDetails.hidden = true;
                return;
            }

            document.getElementById("detailOrderId").textContent =
                selectedOrder.order_id ?? "—";

            document.getElementById("detailTracking").textContent =
                selectedOrder.tracking_number ?? "—";

            document.getElementById("detailSize").textContent =
                selectedOrder.package_size ?? "—";

            document.getElementById("detailWeight").textContent =
                selectedOrder.weight_lbs !== null
                    ? selectedOrder.weight_lbs + " lbs"
                    : "—";

            document.getElementById("detailOrderDate").textContent =
                selectedOrder.order_date ?? "—";

            document.getElementById("detailDeliveryDate").textContent =
                selectedOrder.delivery_date ?? "—";

            orderDetails.hidden = false;
        });
    }

    // -----------------------------------------
    // SUBMIT RETURN REQUEST
    // -----------------------------------------

    if (form) {

        form.addEventListener("submit", async function (event) {

            event.preventDefault();

            const orderId = orderSelect.value;

            const reason = document.getElementById("returnReason").value;

            if (!orderId || !reason) {
                showMessage(
                    "Please select an order and a return reason.",
                    "error"
                );
                return;
            }

            submitButton.disabled = true;
            submitButton.textContent = "Submitting...";

            try {

                const response = await fetch(submitUrl, {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },

                    body: JSON.stringify({
                        order_id: orderId,
                        reason: reason
                    })
                });

                const result = await response.json();

                if (!response.ok || !result.success) {

                    showMessage(
                        result.message || "Unable to submit your return request.",
                        "error"
                    );

                    return;
                }

                showMessage(
                    result.message +
                    " Return ID: " + result.return_id,
                    "success"
                );

                form.reset();

                orderDetails.hidden = true;

                // Reload to refresh eligible orders and return history.
                window.setTimeout(function () {
                    window.location.reload();
                }, 1500);

            } catch (error) {

                console.error("Return submission error:", error);

                showMessage(
                    "A connection error occurred. Please try again.",
                    "error"
                );

            } finally {

                submitButton.disabled = false;
                submitButton.textContent = "Submit Return Request";
            }
        });
    }

});
