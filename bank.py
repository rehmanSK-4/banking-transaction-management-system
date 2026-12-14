#cd /Users/skr/Documents/hyper/project2
#/Users/skr/Documents/hyper/venv312/bin/python bank.py

import mysql.connector
from database import connect_db
from decimal import Decimal, InvalidOperation
from getpass import getpass
from models import BankAccount

    
def main():

        connection = connect_db()

        if connection:
            print("Successfully connected to database.")
            cursor = None

            try:
                cursor = connection.cursor()

                account_ID = int(input("Enter account ID :"))

                query = "SELECT account_id,account_holder,balance FROM accounts WHERE account_id = %s"
                cursor.execute(query,(account_ID,))

                account = cursor.fetchone()
                connection.commit()

                if account:
                    account1 = BankAccount(account[0],account[1],account[2])
                    account1.display_details()
                    
                    while True:

                        choice = input("Enter D - DEPOSIT, W - Withdraw, T - Transfer, H - Transaction History, E - Exit : ").upper()

                        if choice == "D":
                            try:
                                amount = Decimal(input("Enter deposit amount: "))
                                account1.deposit(amount, connection)
                            except InvalidOperation:
                                print("Enter a valid deposit amount.")

                        elif choice == "W":
                            try:
                                amount = Decimal(input("Enter withdrawal amount: "))
                                account1.withdraw(amount, connection)
                            except InvalidOperation:
                                print("Enter a valid withdrawal amount.")
                        elif choice == "T":
                            try:
                                recipient_id = int(input("Enter recipient account_id : "))
                                amount = Decimal(input("Enter Amount to transfer :"))
                            except (ValueError,InvalidOperation) as err:
                                print("Invalid Entry.",err)
                            else:
                                account1.transfer(recipient_id,amount,connection)
                        elif choice == "H":
                            account1.transaction_history(connection)
                        elif choice == "E":
                            break

                        else:
                            print("Invalid choice.")

                else:
                    print("Account is not found.")
            except ValueError:
                print("Enter Valid account_ID")

            except mysql.connector.Error as err:
                print("database error",err)
            finally:
                if cursor:
                    cursor.close()

                connection.close()
                print("database closed")
        else :
            print("Unable to connect to the database.")

if __name__ == "__main__":
       
    main()
                    