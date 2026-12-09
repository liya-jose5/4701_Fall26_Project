document.addEventListener("DOMContentLoaded", function () {

    const orderForm = document.getElementById("orderForm");
    const orderMessage = document.getElementById("orderMessage");

    const hazardousCheckbox = document.getElementById("hazardous");
    const internationalCheckbox = document.getElementById("international");

    const hazmatFields = document.getElementById("hazmatFields");
    const internationalFields = document.getElementById("internationalFields");

    const hazmatClass = document.getElementById("hazmat_class");

    const destinationCountry = document.getElementById("destination_country");
    const customsNumber = document.getElementById("customs_declaration_no");
    const declaredValue = document.getElementById("declared_value");

    const billingType = document.getElementById("billing_type");
    const cardGroup = document.getElementById("cardGroup");
    const cardLast4 = document.getElementById("card_last4");

    const submitButton = document.getElementById("submitOrder");

    const orderSuccess = document.getElementById("orderSuccess");
    const successMessage = document.getElementById("successMessage");

    const newOrderButton = document.getElementById("newOrderButton");


    // -----------------------------------------
    // DISPLAY MESSAGE
    // -----------------------------------------
    function showMessage(message, type) {

        orderMessage.textContent = message;
        orderMessage.className = "order-message " + type;

        orderMessage.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }


    function clearMessage() {
        orderMessage.textContent = "";
        orderMessage.className = "order-message";
    }


    // -----------------------------------------
    // HAZARDOUS SHIPMENT FIELDS
    // -----------------------------------------
    function toggleHazmatFields() {

        const enabled = hazardousCheckbox.checked;

        hazmatFields.classList.toggle("hidden", !enabled);
        hazmatClass.required = enabled;

        if (!enabled) {
            hazmatClass.value = "";
        }
    }


    // -----------------------------------------
    // INTERNATIONAL SHIPMENT FIELDS
    // -----------------------------------------
    function toggleInternationalFields() {

        const enabled = internationalCheckbox.checked;

        internationalFields.classList.toggle("hidden", !enabled);

        destinationCountry.required = enabled;
        customsNumber.required = enabled;
        declaredValue.required = enabled;

        if (!enabled) {
            destinationCountry.value = "";
            customsNumber.value = "";
            declaredValue.value = "";
        }
    }


    // -----------------------------------------
    // CREDIT CARD FIELD
    // -----------------------------------------
    function toggleCardField() {

        const creditCardSelected = billingType.value === "CREDIT_CARD";

        cardGroup.classList.toggle("hidden", !creditCardSelected);
        cardLast4.required = creditCardSelected;

        if (!creditCardSelected) {
            cardLast4.value = "";
        }
    }


    hazardousCheckbox.addEventListener("change", toggleHazmatFields);

    internationalCheckbox.addEventListener(
        "change",
        toggleInternationalFields
    );

    billingType.addEventListener("change", toggleCardField);


    // -----------------------------------------
    // FORM SUBMISSION
    // -----------------------------------------
    orderForm.addEventListener("submit", async function (event) {

        event.preventDefault();
        clearMessage();

        if (!orderForm.reportValidity()) {
            return;
        }

        const amount = Number(document.getElementById("amount").value);
        const weight = Number(document.getElementById("weight_lbs").value);

        if (!Number.isFinite(amount) || amount < 0) {
            showMessage("Enter a valid shipping amount.", "error");
            return;
        }

        if (!Number.isFinite(weight) || weight <= 0) {
            showMessage("Package weight must be greater than zero.", "error");
            return;
        }

        // -------------------------------------
        // BUILD REQUEST DATA
        // -------------------------------------
        const orderData = {

            package_size:
                document.getElementById("package_size").value,

            weight_lbs:
                document.getElementById("weight_lbs").value,

            amount:
                document.getElementById("amount").value,

            billing_type:
                billingType.value,

            prepaid:
                document.getElementById("prepaid").value,

            card_last4:
                cardLast4.value,

            hazardous:
                hazardousCheckbox.checked,

            hazmat_class:
                hazmatClass.value,

            international:
                internationalCheckbox.checked,

            destination_country:
                destinationCountry.value,

            customs_declaration_no:
                customsNumber.value,

            declared_value:
                declaredValue.value
        };


        // -------------------------------------
        // SEND REQUEST TO FLASK
        // -------------------------------------
        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";

        try {

            const response = await fetch(
                orderForm.dataset.submitUrl,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    credentials: "same-origin",
                    body: JSON.stringify(orderData)
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.message || "Unable to submit your order."
                );
            }

            // ---------------------------------
            // DISPLAY SUCCESS
            // ---------------------------------
            orderForm.classList.add("hidden");

            successMessage.textContent =
                result.message +
                " Order ID: " + result.order_id +
                ". Package ID: " + result.package_id +
                ". Tracking number: " + result.tracking_number + ".";

            orderSuccess.classList.remove("hidden");

            orderSuccess.scrollIntoView({
                behavior: "smooth",
                block: "center"
            });

        } catch (error) {

            showMessage(error.message, "error");

        } finally {

            submitButton.disabled = false;
            submitButton.textContent = "Place Order";
        }
    });


    // -----------------------------------------
    // RESET FORM
    // -----------------------------------------
    orderForm.addEventListener("reset", function () {

        setTimeout(function () {

            clearMessage();

            toggleHazmatFields();
            toggleInternationalFields();
            toggleCardField();

        }, 0);
    });


    // -----------------------------------------
    // PLACE ANOTHER ORDER
    // -----------------------------------------
    newOrderButton.addEventListener("click", function () {

        orderForm.reset();

        orderSuccess.classList.add("hidden");
        orderForm.classList.remove("hidden");

        clearMessage();

        orderForm.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    });


    // INITIAL FIELD STATE
    toggleHazmatFields();
    toggleInternationalFields();
    toggleCardField();

});
