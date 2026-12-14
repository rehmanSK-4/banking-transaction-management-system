
let currentPage = 1;
const pageSize = 5;
let selectedAccountId = 1;
let hasMoreTransactions = true;
async function loadDashboard() {
    try {
        const response = await fetch(`http://127.0.0.1:8000/accounts/${selectedAccountId}/dashboard`);
        console.log("Dashboard HTTP status:", response.status);

        if (!response.ok) {
            if (response.status === 404) {
                document.getElementById("account-message").textContent =
                    "Account not found.";

                document.getElementById("account-holder").textContent = "-";
                document.getElementById("account-id").textContent = "-";
                document.getElementById("balance").textContent = "-";
                document.getElementById("deposits").textContent = "-";
                document.getElementById("withdrawals").textContent = "-";
                document.getElementById("sent").textContent = "-";
                document.getElementById("received").textContent = "-";
                document.getElementById("count").textContent = "-";

                document.getElementById("transactions").innerHTML = "";
                document.getElementById("page-number").textContent = "Page 1";
                document.getElementById("previous-btn").disabled = true;
                document.getElementById("next-btn").disabled = true;

                return;
            }

            throw new Error("Failed to fetch dashboard");
        }

        const data = await response.json();
        document.getElementById("account-message").textContent = "";

        document.getElementById("account-holder").textContent =
        data.account_holder;

        document.getElementById("account-id").textContent =
            data.account_id;

        document.getElementById("balance").textContent =
            "₹" + data.current_balance.toLocaleString("en-IN");
        document.getElementById("deposits").textContent =
            "₹" + data.total_deposits.toLocaleString("en-IN");

        document.getElementById("withdrawals").textContent =
            "₹" + data.total_withdrawals.toLocaleString("en-IN");

        document.getElementById("sent").textContent =
            "₹" + data.total_transfers_sent.toLocaleString("en-IN");

        document.getElementById("received").textContent =
            "₹" + data.total_transfers_received.toLocaleString("en-IN");

        document.getElementById("count").textContent =
            data.transaction_count;

    } catch (error) {
        console.error("Error:", error);
    }
}

async function loadTransactions() {
    try {
        const filter = document.getElementById("transaction-filter").value;

        const offset = (currentPage - 1) * pageSize;

        let url = `http://127.0.0.1:8000/accounts/${selectedAccountId}/transactions?limit=${pageSize}&offset=${offset}`;

        if (filter) {
            url += `&transaction_type=${filter}`;
        }

        const response = await fetch(url);

        if (!response.ok) {
            throw new Error("Failed to fetch transactions");
        }

        const transactions = await response.json();

        const tableBody = document.getElementById("transactions");

        tableBody.innerHTML = "";

        if (transactions.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 5;
            cell.textContent = "No transactions found.";

            row.appendChild(cell);
            tableBody.appendChild(row);

            document.getElementById("page-number").textContent =
                `Page ${currentPage}`;

            document.getElementById("previous-btn").disabled =
                currentPage === 1;

            document.getElementById("next-btn").disabled = true;

            return;
        }

        transactions.forEach(transaction => {
            const row = document.createElement("tr");

            const accountDetails = transaction.transaction_type === "DEPOSIT"
                ? `To: ${transaction.to_account}`
                : transaction.transaction_type === "WITHDRAWAL"
                    ? `From: ${transaction.from_account}`
                    : `From: ${transaction.from_account} → To: ${transaction.to_account}`;

            const values = [
                transaction.transaction_id,
                transaction.transaction_type,
                "₹" + Number(transaction.amount).toLocaleString("en-IN"),
                new Date(transaction.transaction_date).toLocaleString("en-IN"),
                accountDetails
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            tableBody.appendChild(row);
        });
        document.getElementById("page-number").textContent =
            `Page ${currentPage}`;

        document.getElementById("previous-btn").disabled =
            currentPage === 1;

        hasMoreTransactions = transactions.length === pageSize;

        document.getElementById("next-btn").disabled =
            !hasMoreTransactions;

    } catch (error) {
        console.error("Transaction Error:", error);
    }
}document.getElementById("next-btn").addEventListener("click", () => {
    if(hasMoreTransactions){
        currentPage++;
        loadTransactions();
    }
});

document.getElementById("previous-btn").addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        loadTransactions();
    }
});
document.getElementById("transaction-filter").addEventListener("change", () => {
    currentPage = 1;
    loadTransactions();
});

loadDashboard();
loadTransactions();

document.getElementById("deposit-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const amount = Number(
        document.getElementById("deposit-amount").value
    );

    if (!Number.isFinite(amount) || amount <= 0 || amount > 1000000) {
        document.getElementById("deposit-message").textContent =
            "Enter an amount between 0.01 and 10,00,000.";

        return;
    }
    const submitButton = event.target.querySelector("button");

    if (submitButton.disabled) {
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Processing...";

    const message = document.getElementById("deposit-message");

    try {
        const response = await fetch("http://127.0.0.1:8000/deposit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                account_id:  selectedAccountId,
                amount: amount
            })
        });

        const data = await response.json();

        if (!response.ok) {
            message.textContent = data.detail || "Deposit failed";
            return;
        }

        message.textContent = data.message;

        document.getElementById("deposit-amount").value = "";

        // Refresh dashboard and transaction history
        loadDashboard();
        loadTransactions();

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
        console.error(error);
    }
    finally {
        submitButton.disabled = false;
        submitButton.textContent = "Deposit";
    }
});


document.getElementById("withdraw-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const amount = Number(
        document.getElementById("withdraw-amount").value
    );

    if (!Number.isFinite(amount) || amount <= 0 || amount > 1000000) {
        document.getElementById("withdraw-message").textContent =
            "Enter an amount between 0.01 and 10,00,000.";

        return;
    }
    const submitButton = event.target.querySelector("button");

    if (submitButton.disabled) {
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Processing...";

    const message = document.getElementById("withdraw-message");

    try {
        const response = await fetch("http://127.0.0.1:8000/withdraw", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                account_id: selectedAccountId,
                amount: amount
            })
        });

        const data = await response.json();

        if (!response.ok) {
            message.textContent = data.detail || "Withdrawal failed";
            return;
        }

        message.textContent = data.message;

        document.getElementById("withdraw-amount").value = "";

        // Refresh dashboard and transaction history
        loadDashboard();
        loadTransactions();

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
        console.error(error);
    }finally {
        submitButton.disabled = false;
        submitButton.textContent = "Withdraw";
    }
});


document.getElementById("transfer-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const receiverId = Number(
        document.getElementById("receiver-id").value
    );

    const amount = Number(
        document.getElementById("transfer-amount").value
    );

    const message = document.getElementById("transfer-message");

    if (!Number.isInteger(receiverId) || receiverId <= 0) {
        message.textContent = "Enter a valid receiver account ID.";
        return;
    }

    if (receiverId === selectedAccountId) {
        message.textContent = "You cannot transfer money to the same account.";
        return;
    }

    if (!Number.isFinite(amount) || amount <= 0 || amount > 1000000) {
        message.textContent = "Enter an amount between 0.01 and 10,00,000.";
        return;
    }
    const submitButton = event.target.querySelector("button");

    if (submitButton.disabled) {
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Processing...";


    try {
        const response = await fetch("http://127.0.0.1:8000/transfer", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                from_account: selectedAccountId,
                to_account: receiverId,
                amount: amount
            })
        });

        const data = await response.json();

        if (!response.ok) {
            message.textContent = data.detail || "Transfer failed";
            return;
        }

        message.textContent = data.message;

        document.getElementById("transfer-form").reset();

        // Refresh sender dashboard and transaction history
        loadDashboard();
        loadTransactions();

    } catch (error) {
        message.textContent = "Unable to connect to the server.";
        console.error(error);
    }finally {
        submitButton.disabled = false;
        submitButton.textContent = "Transfer";
    }
});

document.getElementById("account-form").addEventListener("submit", (event) => {
    event.preventDefault();

    const accountId = Number(
        document.getElementById("selected-account").value
    );
    if (!Number.isInteger(accountId) || accountId <= 0) {
        document.getElementById("account-message").textContent =
            "Please enter a valid account ID.";
        return;
    }

    selectedAccountId = accountId;
    document.getElementById("deposit-message").textContent = "";
    document.getElementById("withdraw-message").textContent = "";
    document.getElementById("transfer-message").textContent = "";

    // Reset pagination when switching accounts
    currentPage = 1;

    document.getElementById("account-message").textContent =
        `Loading Account ${selectedAccountId}...`;

    loadDashboard();
    loadTransactions();
});

