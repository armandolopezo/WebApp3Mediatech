
az deployment group create \
  --resource-group <TU-RESOURCE-GROUP> \
  --template-file main.bicep \
  --parameters storageAccountName=<tuaccountstorage123> tableName=PageVisits
