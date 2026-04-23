from abc import ABC, abstractclassmethod, abstractproperty 
from datetime import datetime

class Client:
  def __init__(self, address):
    self.address = address
    self.accounts = []

    def make_transaction(self, account, transaction):
      transaction.register(account)

    def add_account(self, account):
      self.accounts.append(account)

class NaturalPerson(Client):
  def __init__(self, name, date_of_birth, cpf, address):
    super().__init__(address)
    self.name = name
    self.date_of_birth = date_of_birth
    self.cpf = cpf


class Account:
  def __init__(self, client, number):
    self._balance = 0
    self._number = number
    self._agency = "0001"
    self._client = client
    self._history = History()

  @classmethod
  def new_account(cls, client, number):
    return cls(client, number)
  
  @property
  def balance(self):
    return self._balance
  
  @property
  def number(self):
    return self._number
  
  @property
  def agency(self):
    return self._agency
  
  @property
  def client(self):
    return self._client
  
  @property
  def history(self):
    return self._history
  
  def withdraw(self, amount):
    amount = self.amount
    exceeded_balance = amount > self._balance

    if amount <= 0:
      print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
      return False

    if exceeded_balance:
      print("\n@@@ Operação falhou! Você não tem saldo suficiente. @@@")
      return False

    self._balance -= amount
    ## self._history.add_transaction(Transaction("withdraw", amount))
    return True
  
  def deposit(self, amount):
    amount = self.amount

    if amount <= 0:
      print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
      return False

    self._balance += amount
    ## self._history.add_transaction(Transaction("deposit", amount))
    return True

class CurrentAccount(Account):
  def __init__(self, client, number, overdraft_limit=500, withdrawal_limit=3):
    super().__init__(client, number)
    self.overdraft_limit = overdraft_limit
    self.withdrawal_limit = withdrawal_limit

  def withdraw(self, amount):
    number_of_withdrawals = len(
      [transaction for transaction in self.history.transactions
       if transaction.type == Withdraw.__name__ 
       and transaction.date.date() == datetime.now().date()
      ]
    )

    overdraft_limit = amount > self.overdraft_limit
    withdrawal_limit = number_of_withdrawals >= self.withdrawal_limit

    if overdraft_limit:
      print("\n@@@ Operação falhou! Você excedeu o limite de saque. @@@")
      return False
    
    elif withdrawal_limit:
      print("\n@@@ Operação falhou! Você excedeu o limite de saques diários. @@@")
      return False
    
    else:
      return super().withdraw(amount)
    
  def __str__(self):
    return f"""\
      Agência:\t{self.agency}
      C/C:\t\t{self.number}
      Titular:\t{self.client.name}
      Saldo:\t\tR$ {self.balance:.2f}
    """
  
class History:
  def __init__(self):
    self._transactions = []

  @property
  def transactions(self):
    return self._transactions
  
  def add_transaction(self, transaction):
    self._transactions.append(
      {
        "type": transaction.__class__.__name__,
        "amount": transaction.amount,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
      }
    )

class Transaction(ABC):
  @property
  @abstractproperty
  def amount(self):
    pass

  @abstractclassmethod
  def register(self, account):
    pass

class Withdraw(Transaction):
  def __init__(self, amount):
    self._amount = amount

  @property
  def amount(self):
    return self._amount
  
  def register(self, account):
    success_transaction = account.withdraw(self.amount)
    if success_transaction:
      account.history.add_transaction(self)

class Deposit(Transaction):
  def __init__(self, amount):
    self._amount = amount

  @property
  def amount(self):
    return self._amount
  
  def register(self, account):
    success_transaction = account.deposit(self.amount)
    if success_transaction:
      account.history.add_transaction(self)

 