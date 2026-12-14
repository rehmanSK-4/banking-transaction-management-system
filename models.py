import mysql.connector

class BankAccount:

    def __init__(self,account_id,account_holder,balance):
        self.account_id = account_id
        self.account_holder = account_holder
        self.balance = balance

    def display_details(self):

        print("\n-----Account Details-----")
        print(f"Account ID : {self.account_id}")
        print(f"Account_Holder : {self.account_holder}")
        print(f"Balance : {self.balance:.2f}")

    def check_balance(self):
        print(f"Current Balance : {self.balance:.2f}")

    def deposit(self,amount,connection):

        if amount <= 0:
            print("Amount must be greater than Zero.")
            return
        
        cursor = None

        try:
            cursor = connection.cursor()
            connection.start_transaction()

            query = """
                UPDATE accounts
                SET balance = balance + %s
                WHERE account_id = %s
                """
            cursor.execute(query,(amount,self.account_id))

            if cursor.rowcount != 1:
                raise ValueError("Account Not Found")
            
            query = """
                INSERT INTO transactions
                (from_account,to_account,transaction_type,amount)
                VALUES(NULL,%s,'DEPOSIT',%s)
                """
            cursor.execute(query,(self.account_id,amount))
            connection.commit()

            self.balance += amount
            print(f"Deposited Amount : {amount:.2f}")
            print(f"Current Balance : {self.balance:.2f}")
            return self.balance

        except ValueError as err:
            connection.rollback()
            print(err)
        
        except mysql.connector.Error as err:
            connection.rollback()
            print("Database Error",err)

        finally:
            if cursor:
                cursor.close()
    
    def withdraw(self,amount,connection):

        if amount <= 0:
            print("Amount should be greater than Zero.")
            return 
        
        cursor = None

        try:
            cursor = connection.cursor()
            connection.start_transaction()

            query = """
            UPDATE accounts
            SET balance = balance - %s
            WHERE account_id = %s
            AND balance >= %s    
            """
            cursor.execute(query,(amount,self.account_id,amount))

            if cursor.rowcount != 1:
                raise ValueError("Insufficient balance Or Account can't found.")
            
            query = """
            INSERT INTO transactions
            (from_account,to_account,transaction_type,amount) 
            VALUES(%s,NULL,'WITHDRAWAL',%s)
            """
            cursor.execute(query,(self.account_id,amount))

            connection.commit()

            self.balance -= amount
            print(f"Withdrawal amount : {amount:.2f}")
            print(f"Current Balance : {self.balance:.2f}")
            return self.balance

        except ValueError as err:
            connection.rollback()
            print(err)
        
        except mysql.connector.Error as err:
            connection.rollback()
            print("Datbase error",err)

        finally:
            if cursor:
                cursor.close()
    def transaction_history(self,connection,transaction_type=None,limit=5,offset=0):
        cursor = None

        try:
            cursor = connection.cursor()

            query = """
            SELECT transaction_id,transaction_type,amount,transaction_date,
            from_account,to_account FROM transactions 
            WHERE (from_account = %s OR to_account = %s) AND (%s IS NULL OR transaction_type = %s) ORDER BY transaction_date DESC 
            LIMIT %s OFFSET %s   
            """

            cursor.execute(query,(self.account_id,self.account_id,transaction_type,transaction_type,limit,offset))

            transactions = cursor.fetchall()

            if not transactions:
                return[]
            
            return transactions
        except mysql.connector.Error as err:
            print("Database Error",err)
            raise
        
        finally:
            if cursor:
                cursor.close()
    def transfer(self,receiver_id,amount,connection):
        cursor = None
        try:
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")
            if receiver_id == self.account_id :
                raise ValueError("recipient and sender both are same.No transfer of money.")
                

            connection.start_transaction()
            cursor = connection.cursor()

            query = " SELECT account_id FROM accounts WHERE account_id = %s"

            cursor.execute(query,(receiver_id,))
            found = cursor.fetchone()

            if not found:
                raise ValueError("Reciepient Account not found.")
            
            query = " UPDATE accounts SET balance = balance - %s WHERE account_id = %s AND balance >= %s"

            cursor.execute(query,(amount,self.account_id,amount))

            if cursor.rowcount != 1:
                raise ValueError("Insufficient balance or sender account not found.")
            
            query = "UPDATE accounts SET balance = balance + %s WHERE account_id = %s"
            cursor.execute(query,(amount,receiver_id))

            if cursor.rowcount != 1:
                raise ValueError("Recipient account not found.")
            
            query = "INSERT INTO transactions(from_account,to_account,transaction_type,amount) VALUES(%s,%s,'TRANSFER',%s)"
            cursor.execute(query,(self.account_id,receiver_id,amount))

            connection.commit()

            self.balance -= amount
            print(f"Successfully transferred: {amount:.2f}")
            print(f"Remaining balance: {self.balance:.2f}")
            return self.balance

        except ValueError:
            connection.rollback()
            raise
        
        except mysql.connector.Error:
            connection.rollback()
            raise

        finally:
            if cursor:
                cursor.close()

    def transaction_summary(self,connection):

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                SELECT COALESCE(SUM(CASE WHEN transaction_type = "DEPOSIT" THEN amount ELSE 0 END),0) AS total_deposits,
                COALESCE(SUM(CASE WHEN transaction_type = "WITHDRAWAL" THEN amount ELSE 0 END),0) AS total_withdrawals,
                COALESCE(SUM(CASE WHEN transaction_type = "TRANSFER" AND from_account=%s THEN amount ELSE 0 END),0) AS total_transfers_sent,
                COALESCE(SUM(CASE WHEN transaction_type = "TRANSFER" AND to_account=%s THEN amount ELSE 0 END),0) AS total_transfers_received,
                COUNT(*) AS transaction_count
                FROM transactions WHERE from_account=%s OR to_account=%s
            """
            cursor.execute(query,(self.account_id,self.account_id,self.account_id,self.account_id))

            summary = cursor.fetchone()

            return summary
        except mysql.connector.Error as err:
            print("Database Error",err)
            raise
        finally:
            if cursor:
                cursor.close()
