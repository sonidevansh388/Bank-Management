
import streamlit as st
import json
import random
import string
import os

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="MyBank",
    page_icon="🏦",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: white;
}
[data-testid="stSidebar"] {
    background-color: #172338;
}
h1, h2, h3 {
    color: #60A5FA;
}
div[data-testid="stMetric"] {
    background: #1E293B;
    padding: 20px;
    border-radius: 12px;
}
.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

class Bank:

    database = "data.json"

    @classmethod
    def load_data(cls):
        if os.path.exists(cls.database):
            try:
                with open(cls.database, "r") as fs:
                    data = json.load(fs)
                    return data if isinstance(data, list) else []
            except (json.JSONDecodeError, OSError):
                return []
        return []

    @classmethod
    def update(cls):
        with open(cls.database, "w") as fs:
            json.dump(cls.data, fs, indent=4)

    @classmethod
    def generate_accountno(cls):
        while True:
            digits = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()", k=2)

            account = digits + alpha + special
            random.shuffle(account)

            account_no = "".join(account)

            if not any(u["accountNo."] == account_no for u in cls.data):
                return account_no

    @classmethod
    def find_user(cls, account, pin):
        for user in cls.data:
            if user["accountNo."] == account and str(user["pin"]) == str(pin):
                return user
        return None


Bank.data = Bank.load_data()


# ---------------- SIDEBAR ----------------

st.sidebar.title("🏦 MyBank")
st.sidebar.caption("Bank Management System")
st.sidebar.divider()

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Create Account",
        "Deposit Money",
        "Withdraw Money",
        "Show Details",
        "Update Details",
        "Delete Account"
    ]
)

st.sidebar.divider()
st.sidebar.info("Welcome to MyBank")


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.title("🏦 MyBank Dashboard")
    st.write("Welcome to your banking management system.")

    total_users = len(Bank.data)
    total_balance = sum(user["balance"] for user in Bank.data)

    col1, col2 = st.columns(2)

    col1.metric("Total Accounts", total_users)
    col2.metric("Total Balance", f"₹ {total_balance:,}")

    st.divider()

    st.subheader("Recent Accounts")

    if Bank.data:
        for user in Bank.data[-5:]:
            st.write(
                f"👤 {user['name']}  |  Account: {user['accountNo.']}"
            )
    else:
        st.info("No accounts created yet.")


# ---------------- CREATE ACCOUNT ----------------

elif menu == "Create Account":

    st.title("📝 Create New Account")
    st.write("Fill the details to create your bank account.")

    with st.form("create_form"):

        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=1, max_value=120)
        contact = st.text_input("Contact Number")
        email = st.text_input("Email Address")
        pin = st.text_input("Create 4 Digit PIN", type="password",
                            max_chars=4)

        submit = st.form_submit_button("Create Account")

        if submit:

            if not name.strip() or not email.strip():
                st.error("Please fill all required details.")

            elif age < 18:
                st.error("You must be 18 or older.")

            elif len(contact) != 10 or not contact.isdigit():
                st.error("Enter a valid 10 digit contact number.")

            elif len(pin) != 4 or not pin.isdigit():
                st.error("PIN must contain exactly 4 digits.")

            else:
                account = {
                    "name": name.strip(),
                    "age": int(age),
                    "contact": contact,
                    "email": email.strip(),
                    "pin": pin,
                    "accountNo.": Bank.generate_accountno(),
                    "balance": 0
                }

                Bank.data.append(account)
                Bank.update()

                st.success("Account created successfully!")
                st.write("Your Account Number:", account["accountNo."])
                st.info("Please save your account number safely.")


# ---------------- DEPOSIT MONEY ----------------

elif menu == "Deposit Money":

    st.title("💰 Deposit Money")

    with st.form("deposit_form"):

        account = st.text_input("Account Number")
        pin = st.text_input("4 Digit PIN", type="password")
        amount = st.number_input("Deposit Amount (₹)", min_value=0)

        submit = st.form_submit_button("Deposit Money")

        if submit:

            user = Bank.find_user(account, pin)

            if user is None:
                st.error("Invalid account number or PIN.")

            elif amount <= 0 or amount > 10000:
                st.error("Enter an amount between ₹1 and ₹10,000.")

            else:
                user["balance"] += amount
                Bank.update()

                st.success("Money deposited successfully!")
                st.metric("Updated Balance", f"₹ {user['balance']:,}")


# ---------------- WITHDRAW MONEY ----------------

elif menu == "Withdraw Money":

    st.title("💸 Withdraw Money")

    with st.form("withdraw_form"):

        account = st.text_input("Account Number")
        pin = st.text_input("4 Digit PIN", type="password")
        amount = st.number_input("Withdraw Amount (₹)", min_value=0)

        submit = st.form_submit_button("Withdraw Money")

        if submit:

            user = Bank.find_user(account, pin)

            if user is None:
                st.error("Invalid account number or PIN.")

            elif amount <= 0:
                st.error("Enter a valid amount.")

            elif user["balance"] < amount:
                st.error("Insufficient funds.")

            else:
                user["balance"] -= amount
                Bank.update()

                st.success("Money withdrawn successfully!")
                st.metric("Remaining Balance", f"₹ {user['balance']:,}")


# ---------------- SHOW DETAILS ----------------

elif menu == "Show Details":

    st.title("👤 Account Details")

    with st.form("details_form"):

        account = st.text_input("Account Number")
        pin = st.text_input("4 Digit PIN", type="password")

        submit = st.form_submit_button("View Details")

        if submit:

            user = Bank.find_user(account, pin)

            if user is None:
                st.error("Account not found.")

            else:
                st.success("Account found!")

                col1, col2 = st.columns(2)

                col1.write("**Name:** " + user["name"])
                col1.write("**Age:** " + str(user["age"]))
                col1.write("**Email:** " + user["email"])

                col2.write("**Contact:** " + user["contact"])
                col2.write("**Account Number:** " + user["accountNo."])
                col2.metric("Available Balance",
                            f"₹ {user['balance']:,}")


# ---------------- UPDATE DETAILS ----------------

elif menu == "Update Details":

    st.title("✏️ Update Account Details")

    with st.form("update_form"):

        account = st.text_input("Account Number")
        pin = st.text_input("Current PIN", type="password")

        st.caption("Leave fields empty if you don't want to change them.")

        name = st.text_input("New Name")
        age = st.text_input("New Age")
        contact = st.text_input("New Contact")
        email = st.text_input("New Email")
        new_pin = st.text_input("New PIN", type="password",
                                max_chars=4)

        submit = st.form_submit_button("Update Details")

        if submit:

            user = Bank.find_user(account, pin)

            if user is None:
                st.error("Invalid account number or PIN.")

            elif new_pin and (len(new_pin) != 4 or not new_pin.isdigit()):
                st.error("New PIN must contain exactly 4 digits.")

            elif age and (not age.isdigit() or int(age) < 18):
                st.error("Age must be 18 or above.")

            elif contact and (len(contact) != 10 or not contact.isdigit()):
                st.error("Enter a valid 10 digit contact number.")

            else:
                if name.strip():
                    user["name"] = name.strip()

                if age:
                    user["age"] = int(age)

                if contact:
                    user["contact"] = contact

                if email.strip():
                    user["email"] = email.strip()

                if new_pin:
                    user["pin"] = new_pin

                Bank.update()

                st.success("Account details updated successfully!")


# ---------------- DELETE ACCOUNT ----------------

elif menu == "Delete Account":

    st.title("🗑️ Delete Account")

    st.warning("Deleting an account is a permanent action.")

    with st.form("delete_form"):

        account = st.text_input("Account Number")
        pin = st.text_input("4 Digit PIN", type="password")

        confirm = st.checkbox("I confirm that I want to delete this account.")

        submit = st.form_submit_button("Delete Account")

        if submit:

            user = Bank.find_user(account, pin)

            if user is None:
                st.error("Invalid account number or PIN.")

            elif not confirm:
                st.warning("Please confirm before deleting.")

            else:
                Bank.data.remove(user)
                Bank.update()

                st.success("Account deleted successfully!")

