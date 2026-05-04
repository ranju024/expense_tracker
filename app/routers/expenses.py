'''
owner_id=current_user.id      →  automatically assigns logged in user as owner
filter owner_id == current_user.id  →  users only see their own expenses
403 for wrong owner
exclude_unset=True            →  the magic of PATCH; only includes fields actually sent by user; Everything else untouched in database.
                              →  unset fields are excluded entirely and not set to None; 

Optional without exclude_unset  →  accepts partial data but destroys existing values
exclude_unset without Optional  →  Pydantic requires all fields

PUT    → forgotten fields get default values; previous values are erased

PATCH  →  previous values are preserved; exclude_unset=True prevents forgotten fields from being set to None
'''


from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import schemas, models, oauth2, database
from typing import Optional


router = APIRouter(prefix="/expenses", tags=["Expenses"])

# create a new expense
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.ExpenseResponse)
def expense_create(expense: schemas.ExpenseCreate, db: Session = Depends(database.get_db), 
                   current_user: models.User = Depends(oauth2.get_current_user)):
    new_expense = models.Expense(owner_id=current_user.id, **expense.model_dump())
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return new_expense

# get all expenses
@router.get("/", response_model=schemas.List[schemas.ExpenseResponse])
def get_expenses(db: Session = Depends(database.get_db),
                current_user: models.User = Depends(oauth2.get_current_user),
                limit: int = 10,
                skip: int = 0,
                search: Optional[str] = "",
                category: Optional[str] = None):

    expenses_query = db.query(models.Expense).filter(models.Expense.owner_id == current_user.id)

    if category:
        expenses_query = expenses_query.filter(models.Expense.category == category)

    if search:
        expenses_query = expenses_query.filter(models.Expense.description.contains(search))

    expenses = expenses_query.limit(limit).offset(skip).all()
    return expenses

# get one expense
@router.get("/{id}", response_model=schemas.ExpenseResponse)
def get_expense(id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(oauth2.get_current_user)):
                
    expense = db.query(models.Expense).filter(models.Expense.id == id).first()                    
    if not expense:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND,
                            detail=f"Expense with id = {id} not found")

    if expense.owner_id != current_user.id:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND,
                            detail=f"Not authorized to access this expense")

    return expense

# update entire expense ( PUT )
@router.put("/{id}", response_model = schemas.ExpenseResponse)
def update_expense(id: int, updated_expense: schemas.ExpenseCreate, 
                   db: Session = Depends(database.get_db), 
                   current_user: models.User = Depends(oauth2.get_current_user)):
    expense_query = db.query(models.Expense).filter(models.Expense.id == id)
    expense = expense_query.first()

    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Expense with id = {id} not found")
    
    if expense.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail=f"Not authorized to update this expense")
    
    updated_data = updated_expense.model_dump()
    expense_query.update(updated_data, synchronize_session=False)
    db.commit()
    return expense_query.first()

# Partial Update ( PATCH )
@router.patch("/{id}", response_model = schemas.ExpenseResponse)
def partial_update_expense(id: int, updated_expense: schemas.ExpenseUpdate,
                           db: Session = Depends(database.get_db),
                           current_user: models.User = Depends(oauth2.get_current_user)):
    expense_query = db.query(models.Expense).filter(models.Expense.id == id)
    expense = expense_query.first()

    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Expense with id = {id} not found")
    
    if expense.owner_id != current_user.id:
        print(models.Expense.owner_id)
        print("\n\n, ", current_user.id)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Not autorized to update this expense")

    updated_data = updated_expense.model_dump(exclude_unset=True)
    expense_query.update(updated_data, synchronize_session=False)
    db.commit()
    return expense_query.first()


# Delete an expense
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(id: int, 
                   db: Session = Depends(database.get_db),
                   current_user: models.User = Depends(oauth2.get_current_user)):
    expense_query = db.query(models.Expense).filter(models.Expense.id == id)
    expense = expense_query.first()

    if not expense:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Expense with id = {id} not found")
    
    if expense.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Not autorized to update this expense")

    expense_query.delete(synchronize_session=False)
    db.commit()






