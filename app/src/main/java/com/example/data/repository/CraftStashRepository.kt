package com.example.data.repository

import android.content.Context
import com.example.data.dao.ProjectWithDetails
import com.example.data.dao.SupplyWithBatches
import com.example.data.database.AppDatabase
import com.example.data.entity.*
import com.example.domain.model.MatchStatus
import com.example.domain.model.ProjectStatus
import com.example.domain.model.QuantityMode
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.withContext
import java.util.UUID

class CraftStashRepository(
    private val database: AppDatabase,
    private val context: Context
) {
    private val supplyDao = database.supplyDao()
    private val batchDao = database.batchDao()
    private val locationDao = database.storageLocationDao()
    private val projectDao = database.projectDao()
    private val reqDao = database.projectRequirementDao()
    private val allocDao = database.projectAllocationDao()
    private val consumptionDao = database.consumptionDao()
    private val sourceDao = database.inspirationSourceDao()
    private val galleryDao = database.inspirationGalleryDao()
    private val filterDao = database.savedFilterDao()
    private val settingsDao = database.appSettingsDao()

    val suppliesWithBatchesFlow: Flow<List<SupplyWithBatches>> = supplyDao.getAllSuppliesWithBatches()
    val draftSuppliesFlow: Flow<List<SupplyWithBatches>> = supplyDao.getDraftSuppliesWithBatches()
    val locationsFlow: Flow<List<StorageLocationEntity>> = locationDao.getAllLocationsFlow()
    val projectsWithDetailsFlow: Flow<List<ProjectWithDetails>> = projectDao.getAllProjectsWithDetailsFlow()
    val allAllocationsFlow: Flow<List<ProjectAllocationEntity>> = allocDao.getAllAllocationsFlow()
    val inspirationSourcesFlow: Flow<List<InspirationSourceEntity>> = sourceDao.getAllSourcesFlow()
    val inspirationGalleryFlow: Flow<List<InspirationGalleryItemEntity>> = galleryDao.getAllGalleryItemsFlow()
    val savedFiltersFlow: Flow<List<SavedFilterEntity>> = filterDao.getAllSavedFiltersFlow()

    fun getSupplyFlow(supplyId: String): Flow<SupplyWithBatches?> = supplyDao.getSupplyWithBatchesFlow(supplyId)
    fun getProjectFlow(projectId: String): Flow<ProjectWithDetails?> = projectDao.getProjectWithDetailsFlow(projectId)

    suspend fun getSupplyById(id: String): SupplyWithBatches? = supplyDao.getSupplyWithBatches(id)
    suspend fun findSupplyByBarcode(barcode: String): SupplyWithBatches? = supplyDao.findSupplyByBarcode(barcode)

    suspend fun saveSupply(
        supply: SupplyEntity,
        initialBatch: BatchEntity? = null
    ) = withContext(Dispatchers.IO) {
        supplyDao.insertSupply(supply)
        if (initialBatch != null) {
            batchDao.insertBatch(initialBatch)
        }
    }

    suspend fun updateSupply(supply: SupplyEntity) = withContext(Dispatchers.IO) {
        supplyDao.updateSupply(supply.copy(updatedAt = System.currentTimeMillis()))
    }

    suspend fun deleteSupply(supply: SupplyEntity) = withContext(Dispatchers.IO) {
        supplyDao.deleteSupply(supply)
    }

    suspend fun deleteDraft(draftId: String) = withContext(Dispatchers.IO) {
        supplyDao.deleteDraft(draftId)
    }

    /**
     * Duplicate an existing supply:
     * Copies product attributes, but creates a fresh independent record
     * WITHOUT copying project allocations, reservations, or usage history!
     */
    suspend fun duplicateSupply(
        sourceSupplyId: String,
        newBatchIdentifier: String,
        newQuantityValue: Double?,
        newQuantityMode: QuantityMode,
        newUnit: String?,
        newLocationId: String?
    ): String = withContext(Dispatchers.IO) {
        val original = supplyDao.getSupplyWithBatches(sourceSupplyId)
            ?: throw IllegalArgumentException("Source supply not found")

        val newSupplyId = UUID.randomUUID().toString()
        val newSupply = original.supply.copy(
            id = newSupplyId,
            name = "${original.supply.name} (Copy)",
            createdAt = System.currentTimeMillis(),
            updatedAt = System.currentTimeMillis()
        )
        val newBatch = BatchEntity(
            id = UUID.randomUUID().toString(),
            supplyId = newSupplyId,
            batchIdentifier = newBatchIdentifier,
            quantityMode = newQuantityMode,
            quantityValue = newQuantityValue,
            unit = newUnit,
            storageLocationId = newLocationId,
            createdAt = System.currentTimeMillis(),
            updatedAt = System.currentTimeMillis()
        )

        supplyDao.insertSupply(newSupply)
        batchDao.insertBatch(newBatch)
        newSupplyId
    }

    suspend fun saveBatch(batch: BatchEntity) = withContext(Dispatchers.IO) {
        batchDao.insertBatch(batch)
    }

    suspend fun updateBatch(batch: BatchEntity) = withContext(Dispatchers.IO) {
        batchDao.updateBatch(batch.copy(updatedAt = System.currentTimeMillis()))
    }

    suspend fun deleteBatch(batch: BatchEntity) = withContext(Dispatchers.IO) {
        batchDao.deleteBatch(batch)
    }

    // Storage Locations
    suspend fun saveLocation(location: StorageLocationEntity) = withContext(Dispatchers.IO) {
        locationDao.insertLocation(location)
    }

    suspend fun deleteLocation(location: StorageLocationEntity) = withContext(Dispatchers.IO) {
        locationDao.deleteLocation(location)
    }

    // Projects
    suspend fun saveProject(
        project: ProjectEntity,
        requirements: List<ProjectRequirementEntity> = emptyList()
    ) = withContext(Dispatchers.IO) {
        projectDao.insertProject(project)
        if (requirements.isNotEmpty()) {
            reqDao.insertRequirements(requirements)
        }
    }

    suspend fun updateProject(project: ProjectEntity) = withContext(Dispatchers.IO) {
        projectDao.updateProject(project.copy(updatedAt = System.currentTimeMillis()))
    }

    suspend fun deleteProject(project: ProjectEntity) = withContext(Dispatchers.IO) {
        // Explicitly clear allocations without deleting physical batches
        allocDao.deleteAllocationsForProject(project.id)
        projectDao.deleteProject(project)
    }

    suspend fun saveRequirement(requirement: ProjectRequirementEntity) = withContext(Dispatchers.IO) {
        reqDao.insertRequirement(requirement)
    }

    suspend fun deleteRequirement(requirementId: String) = withContext(Dispatchers.IO) {
        reqDao.deleteRequirementById(requirementId)
    }

    suspend fun allocateBatch(
        allocation: ProjectAllocationEntity
    ) = withContext(Dispatchers.IO) {
        allocDao.insertAllocation(allocation)
    }

    suspend fun removeAllocation(allocationId: String) = withContext(Dispatchers.IO) {
        allocDao.deleteAllocationById(allocationId)
    }

    /**
     * Records confirmed usage (consumption) on completing or advancing a project.
     * Optionally deducts the consumed amount from the physical batch's on-hand quantity atomically.
     */
    suspend fun recordConsumption(
        projectId: String,
        batchId: String,
        quantityUsed: Double?,
        unit: String?,
        notes: String,
        deductFromBatch: Boolean
    ): String = withContext(Dispatchers.IO) {
        val recordId = UUID.randomUUID().toString()
        val record = ConsumptionRecordEntity(
            id = recordId,
            projectId = projectId,
            batchId = batchId,
            quantityUsed = quantityUsed,
            unit = unit,
            timestamp = System.currentTimeMillis(),
            notes = notes
        )

        consumptionDao.insertConsumption(record)

        if (deductFromBatch && quantityUsed != null && quantityUsed > 0) {
            val batch = batchDao.getBatchById(batchId)
            if (batch != null && batch.quantityValue != null && batch.quantityMode == QuantityMode.EXACT) {
                val newQty = maxOf(0.0, batch.quantityValue - quantityUsed)
                val isDepleted = newQty <= 0.0
                batchDao.updateBatch(batch.copy(quantityValue = newQty, isDepleted = isDepleted))
            }
        }

        recordId
    }

    /**
     * Undoes a consumption record, restoring deducted quantities reliably.
     */
    suspend fun undoConsumption(recordId: String) = withContext(Dispatchers.IO) {
        val record = consumptionDao.getConsumptionRecordById(recordId) ?: return@withContext
        if (record.quantityUsed != null && record.quantityUsed > 0) {
            val batch = batchDao.getBatchById(record.batchId)
            if (batch != null && batch.quantityValue != null && batch.quantityMode == QuantityMode.EXACT) {
                val restoredQty = batch.quantityValue + record.quantityUsed
                batchDao.updateBatch(batch.copy(quantityValue = restoredQty, isDepleted = false))
            }
        }
        consumptionDao.deleteConsumption(record)
    }

    fun getConsumptionRecords(projectId: String): Flow<List<ConsumptionRecordEntity>> {
        return consumptionDao.getConsumptionRecordsForProject(projectId)
    }

    // Inspiration sources
    suspend fun saveInspirationSource(source: InspirationSourceEntity) = withContext(Dispatchers.IO) {
        sourceDao.insertSource(source)
    }

    suspend fun updateInspirationSource(source: InspirationSourceEntity) = withContext(Dispatchers.IO) {
        sourceDao.updateSource(source)
    }

    suspend fun deleteInspirationSource(source: InspirationSourceEntity) = withContext(Dispatchers.IO) {
        sourceDao.deleteSource(source)
    }

    suspend fun restoreDefaultInspirationSources() = withContext(Dispatchers.IO) {
        sourceDao.deleteBundledSources()
        sourceDao.insertSources(AppDatabase.DEFAULT_INSPIRATION_SOURCES)
    }

    // Inspiration gallery
    suspend fun saveGalleryItem(item: InspirationGalleryItemEntity) = withContext(Dispatchers.IO) {
        galleryDao.insertGalleryItem(item)
    }

    suspend fun deleteGalleryItem(item: InspirationGalleryItemEntity) = withContext(Dispatchers.IO) {
        galleryDao.deleteGalleryItem(item)
    }

    suspend fun updateGalleryItem(item: InspirationGalleryItemEntity) = withContext(Dispatchers.IO) {
        galleryDao.updateGalleryItem(item)
    }

    // Saved filters
    suspend fun saveFilter(name: String, filterJson: String) = withContext(Dispatchers.IO) {
        filterDao.insertFilter(
            SavedFilterEntity(
                id = UUID.randomUUID().toString(),
                name = name,
                filterJson = filterJson
            )
        )
    }

    suspend fun deleteFilter(filter: SavedFilterEntity) = withContext(Dispatchers.IO) {
        filterDao.deleteFilter(filter)
    }

    // App Settings
    suspend fun getSetting(key: String): String? = withContext(Dispatchers.IO) {
        settingsDao.getValue(key)
    }

    fun getSettingFlow(key: String): Flow<String?> = settingsDao.getValueFlow(key)

    suspend fun setSetting(key: String, value: String) = withContext(Dispatchers.IO) {
        settingsDao.setValue(AppSettingsEntity(key, value))
    }
}
