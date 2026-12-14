from decimal import Decimal
from enum import Enum

from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from database import connect_db
from models import BankAccount





#/Users/skr/Documents/hyper/venv312/bin/python -m uvicorn main:app --reload
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def home():
    return {"message": "Welcome to Banking API"}

@app.get("/accounts/{account_id}")
def get_account(account_id: int):
    connection = connect_db()

    if not connection :
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        SELECT account_id,account_holder,balance
        FROM accounts WHERE account_id = %s
        """
        cursor.execute(query,(account_id,))

        account = cursor.fetchone()

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account is not found."
            )
        return{
            "Account ID" : account[0],
            "Account Holder" : account[1],
            "Balance" : account[2]
        }
    finally:
        if cursor:
            cursor.close()
        connection.close()



@app.get("/search")
def search_account(account_id: int):
    return {
        "account_id": account_id,
        "message": "Account searched successfully"
    }

class DepositRequest(BaseModel):
    account_id: int = Field(gt=0)
    amount: Decimal = Field(
        gt=0,
        le=Decimal("1000000"),
        max_digits=12,
        decimal_places=2
    )


class WithdrawRequest(BaseModel):
    account_id: int = Field(gt=0)
    amount: Decimal = Field(
        gt=0,
        le=Decimal("1000000"),
        max_digits=12,
        decimal_places=2
    )


class TransferRequest(BaseModel):
    from_account: int = Field(gt=0)
    to_account: int = Field(gt=0)
    amount: Decimal = Field(
        gt=0,
        le=Decimal("1000000"),
        max_digits=12,
        decimal_places=2
    )
@app.post("/deposit")
def deposit_money(deposit: DepositRequest):
    
    connection = connect_db()
    if not connection :
        return {"error" : "Database connection failed."}
    
    cursor = None

    try :
        cursor = connection.cursor()

        query = """
        SELECT account_id,account_holder,balance
        FROM accounts WHERE account_id = %s
        """
        cursor.execute(query,(deposit.account_id,))

        account = cursor.fetchone()
        connection.commit()

        if not account :
            return {"error" : "Account not Found."}

        account1 = BankAccount(
            account[0],
            account[1],
            account[2]
        )
        new_balance = account1.deposit(deposit.amount,connection)
        print("DEBUG BALANCE:", repr(new_balance))
        if new_balance is None:
            raise HTTPException(
                status_code=400,
                detail="Deposit failed. Check terminal for the actual error."
            )
        return {
            "message": "Deposit successful",
            "account_id": account[0],
            "deposited_amount": deposit.amount,
            "current_balance": new_balance
        }
    except ValueError as err:
        connection.rollback()
        raise HTTPException(status_code=400, detail=str(err))

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )
    finally:
        if cursor:
            cursor.close()
        connection.close()

@app.post("/withdraw")
def withdraw_money(withdraw:WithdrawRequest):
    connection = connect_db()

    if not connection :
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )
    
    cursor = None

    try:
        cursor = connection.cursor()

        query = "SELECT account_id,account_holder,balance FROM accounts WHERE account_id = %s"
        cursor.execute(query,(withdraw.account_id,))

        account = cursor.fetchone()
        connection.commit()

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Account not found."
            )
        account1 = BankAccount(account[0],account[1],account[2])
        new_balance = account1.withdraw(withdraw.amount,connection)

        if new_balance is None:
            raise HTTPException(
                status_code=400,
                detail="Withdrawal failed.Check Terminal"
            )
        return {
            "message" : "Withdrawal Successful",
            "Account_id" : account[0],
            "Withdrawal Amount" : withdraw.amount,
            "Current Balance" : new_balance
        }
    except HTTPException:
        raise

    except ValueError as err:
        connection.rollback()
        raise HTTPException(status_code=400, detail=str(err))

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )
    finally:
        if cursor:
            cursor.close()
        connection.close()

@app.post("/transfer")
def transfer_money(transfer:TransferRequest):
    if transfer.from_account == transfer.to_account:
        raise HTTPException(
            status_code=400,
            detail="Cannot transfer money to the same account."
        )
    connection = connect_db()

    if not connection:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )   
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        SELECT account_id,account_holder,balance
        FROM accounts WHERE account_id=%s
        """   
        cursor.execute(query,(transfer.from_account,))
        sender = cursor.fetchone()

        

        if not sender:
            raise HTTPException(
                status_code=404,
                detail="Sender Account not found."
            )
        cursor.execute(query,(transfer.to_account,))
        reciever= cursor.fetchone()
        

        if not reciever:
            raise HTTPException(
                status_code=404,
                detail="Reciever Account not found."
            )
        sender_account = BankAccount(sender[0],sender[1],sender[2])
        reciever_account = BankAccount(reciever[0],reciever[1],reciever[2])
        
        new_balance = sender_account.transfer(
            reciever_account.account_id,
            transfer.amount,
            connection
        )
        cursor.execute("SELECT balance FROM accounts WHERE account_id = %s",(transfer.to_account,))
        receiver_result = cursor.fetchone()

        if receiver_result is None:
            raise HTTPException(
                status_code=404,
                detail="Receiver account not found."
            )

        receiver_balance = receiver_result[0]
        if new_balance is None:
            raise HTTPException(
                status_code=400,
                detail="Transfer amount failed.Check Terminal."
            )
        return{
            "message" : "Transfer Successfull",
            "from_account" : sender[0],
            "to_account" : reciever[0],
            "amount" : transfer.amount,
            "sender_balance" : new_balance,
            "receiver_balance": receiver_balance
        }
    except HTTPException:
        raise

    except ValueError as err:
        connection.rollback()
        raise HTTPException(status_code=400, detail=str(err))

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )
    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()
class TransactionType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"
@app.get("/accounts/{account_id}/transactions")
def get_transaction_history(account_id: int = Path(gt=0),transaction_type: TransactionType | None = None,limit: int= Query(default=5, ge=1, le=100),offset:int=Query(default=0, ge=0)):
    
    connection = connect_db()

    if not connection:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed."
        )
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        SELECT account_id, account_holder, balance
        FROM accounts
        WHERE account_id = %s
        """

        cursor.execute(query,(account_id,))
        account = cursor.fetchone()
        
        if account is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found."
            )
        account1 = BankAccount(account[0],account[1],account[2])
        transactions = account1.transaction_history(connection,transaction_type,limit,offset)

        return[
            {
                "transaction_id" : transaction[0],
                "transaction_type" : transaction[1],
                "amount" : transaction[2],
                "transaction_date" : transaction[3],
                "from_account" : transaction[4],
                "to_account" : transaction[5]
            }
            for transaction in transactions
        ]
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve transaction history."
        )
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

@app.get("/accounts/{account_id}/summary")
def get_transaction_summary(account_id: int):
    connection = connect_db()

    if not connection:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )
     
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        SELECT account_id,account_holder,balance FROM accounts 
        WHERE account_id = %s
        """

        cursor.execute(query,(account_id,))

        account = cursor.fetchone()
        

        if account is None:
            raise HTTPException(
                status_code = 404,
                detail = "Account not found."
            )
        account1 = BankAccount(account[0],account[1],account[2])
        summary = account1.transaction_summary(connection)
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    
    return {
    "account_id": account_id,
    "total_deposits": summary[0],
    "total_withdrawals": summary[1],
    "total_transfers_sent": summary[2],
    "total_transfers_received": summary[3],
    "transaction_count": summary[4]
    }

@app.get("/accounts/{account_id}/dashboard")
def account_dashboard(account_id: int):
    connection =connect_db()

    if not connection:
        raise HTTPException(
            status_code=500,
            detail ="Database Connection failed."
        )
    cursor = None

    try:
        cursor = connection.cursor()

        query = """
        SELECT account_id,account_holder,balance FROM accounts
        WHERE account_id = %s
        """

        cursor.execute(query,(account_id,))
        account = cursor.fetchone()

        if account is None:
            raise HTTPException(
                status_code = 404,
                detail= "Account not found."
            )
        account1 = BankAccount(account[0],account[1],account[2])
        summary = account1.transaction_summary(connection)

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

    return {
        "account_id": account[0],
        "account_holder": account[1],
        "current_balance": account[2],
        "total_deposits": summary[0],
        "total_withdrawals": summary[1],
        "total_transfers_sent": summary[2],
        "total_transfers_received": summary[3],
        "transaction_count": summary[4]
    }


@app.get("/test-db")
def test_database():
    connection = connect_db()

    if connection:
        connection.close()
        return {"message": "Database connected successfully"}

    return {"message": "Database connection failed"}