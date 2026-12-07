function selectRole(role) {
    const customerButton =
        document.getElementById("customerButton");

    const employeeButton =
        document.getElementById("employeeButton");

    const selectedRole =
        document.getElementById("selectedRole");

    // Update selected role
    selectedRole.value = role;

    // Update button styling
    customerButton.classList.remove("active");
    employeeButton.classList.remove("active");

    if (role === "customer") {
        customerButton.classList.add("active");
    } else {
        employeeButton.classList.add("active");
    }
}