package com.example.ui.locations

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectDragGesturesAfterLongPress
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.zIndex
import com.example.data.entity.StorageLocationEntity
import com.example.ui.CraftStashViewModel
import com.example.ui.common.EmptyStateView
import kotlinx.coroutines.launch

data class LocationNode(
    val location: StorageLocationEntity,
    val depth: Int
)

fun buildLocationHierarchy(
    allLocations: List<StorageLocationEntity>,
    parentId: String?,
    currentDepth: Int,
    maxDepth: Int = 10
): List<LocationNode> {
    if (currentDepth >= maxDepth) return emptyList()
    val children = allLocations.filter { it.parentId == parentId }.sortedBy { it.name }
    return children.flatMap { child ->
        listOf(LocationNode(child, currentDepth)) +
        buildLocationHierarchy(allLocations, child.id, currentDepth + 1, maxDepth)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StorageLocationsScreen(
    viewModel: CraftStashViewModel,
    onNavigateBack: () -> Unit,
    onSelectLocationForFilter: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    BackHandler { onNavigateBack() }
    val locations by viewModel.locations.collectAsState()
    val allSupplies by viewModel.allSupplies.collectAsState()

    var showAddDialog by remember { mutableStateOf(false) }
    var parentForNewLocation by remember { mutableStateOf<String?>(null) }
    var locationToDelete by remember { mutableStateOf<StorageLocationEntity?>(null) }

    val coroutineScope = rememberCoroutineScope()

    var draggedLocationId by remember { mutableStateOf<String?>(null) }
    var hoverTargetId by remember { mutableStateOf<String?>(null) }
    val dropTargets = remember { mutableStateMapOf<String, Rect>() }

    val flatHierarchy = remember(locations) {
        buildLocationHierarchy(locations, null, 0, 10)
    }

    fun isDescendant(potentialDescendantId: String, ancestorId: String): Boolean {
        if (potentialDescendantId == "ROOT") return false
        var currentId: String? = potentialDescendantId
        while (currentId != null) {
            if (currentId == ancestorId) return true
            currentId = locations.find { it.id == currentId }?.parentId
        }
        return false
    }

    Scaffold(
        modifier = modifier.fillMaxSize(),
        contentWindowInsets = WindowInsets(0.dp),
        topBar = {
            TopAppBar(
                title = { Text("Storage Locations") },
                navigationIcon = {
                    IconButton(onClick = onNavigateBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back")
                    }
                },
                actions = {
                    IconButton(
                        onClick = {
                            parentForNewLocation = null
                            showAddDialog = true
                        },
                        modifier = Modifier.testTag("add_root_location_button")
                    ) {
                        Icon(Icons.Default.AddCircleOutline, contentDescription = "Add root location")
                    }
                }
            )
        },
        floatingActionButton = {
            FloatingActionButton(
                onClick = {
                    parentForNewLocation = null
                    showAddDialog = true
                },
                containerColor = MaterialTheme.colorScheme.primary,
                contentColor = MaterialTheme.colorScheme.onPrimary,
                modifier = Modifier.testTag("add_location_fab")
            ) {
                Icon(Icons.Default.Add, contentDescription = "Add storage location")
            }
        }
    ) { innerPadding ->
        if (locations.isEmpty()) {
            EmptyStateView(
                icon = Icons.Default.Inventory2,
                title = "No Storage Locations",
                description = "Organize your craft room into rooms, bins, rolling carts, shelves, and drawers.",
                actionLabel = "Add First Location",
                onActionClick = {
                    parentForNewLocation = null
                    showAddDialog = true
                },
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
            )
        } else {
            LazyColumn(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                item {
                    Text(
                        text = "Craft Room Hierarchy (Long-press and drag to re-parent. Drop here for root level.)",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold,
                        color = if (hoverTargetId == "ROOT") MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.primary,
                        modifier = Modifier
                            .fillMaxWidth()
                            .background(
                                color = if (hoverTargetId == "ROOT") MaterialTheme.colorScheme.primaryContainer else androidx.compose.ui.graphics.Color.Transparent,
                                shape = RoundedCornerShape(8.dp)
                            )
                            .padding(8.dp)
                            .onGloballyPositioned {
                                dropTargets["ROOT"] = it.boundsInWindow()
                            }
                    )
                }

                items(flatHierarchy, key = { it.location.id }) { node ->
                    LocationCard(
                        location = node.location,
                        itemCount = allSupplies.count { s -> s.batches.any { it.storageLocationId == node.location.id } },
                        depth = node.depth,
                        onAddSubLocation = {
                            parentForNewLocation = node.location.id
                            showAddDialog = true
                        },
                        onDelete = { locationToDelete = node.location },
                        onFilter = {
                            onSelectLocationForFilter(node.location.id)
                            onNavigateBack()
                        },
                        isDragged = draggedLocationId == node.location.id,
                        isHovered = hoverTargetId == node.location.id,
                        onDragStart = { draggedLocationId = node.location.id },
                        onDrag = { _, currentCenter ->
                            val target = dropTargets.entries.find { it.value.contains(currentCenter) }?.key
                            if (target != null && target != draggedLocationId && !isDescendant(target, draggedLocationId!!)) {
                                hoverTargetId = target
                            } else {
                                hoverTargetId = null
                            }
                        },
                        onDragEnd = {
                            if (draggedLocationId != null && hoverTargetId != null) {
                                val draggedLoc = locations.find { it.id == draggedLocationId }
                                if (draggedLoc != null) {
                                    val newParentId = if (hoverTargetId == "ROOT") null else hoverTargetId
                                    if (draggedLoc.parentId != newParentId) {
                                        coroutineScope.launch {
                                            viewModel.repository.saveLocation(draggedLoc.copy(parentId = newParentId))
                                        }
                                    }
                                }
                            }
                            draggedLocationId = null
                            hoverTargetId = null
                        },
                        onDragCancel = {
                            draggedLocationId = null
                            hoverTargetId = null
                        },
                        onGloballyPositioned = { bounds ->
                            dropTargets[node.location.id] = bounds
                        }
                    )
                }
            }
        }
    }

    if (showAddDialog) {
        val parentName = locations.find { it.id == parentForNewLocation }?.name
        AddLocationDialog(
            parentName = parentName,
            onDismiss = { showAddDialog = false },
            onConfirm = { name, notes ->
                viewModel.saveLocation(name, parentForNewLocation, notes)
                showAddDialog = false
            }
        )
    }

    if (locationToDelete != null) {
        AlertDialog(
            onDismissRequest = { locationToDelete = null },
            title = { Text("Delete Location?") },
            text = { Text("Delete \"${locationToDelete?.name}\"? Supplies stored here will simply have their location cleared.") },
            confirmButton = {
                Button(
                    onClick = {
                        locationToDelete?.let { viewModel.deleteLocation(it) }
                        locationToDelete = null
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                ) {
                    Text("Delete")
                }
            },
            dismissButton = {
                TextButton(onClick = { locationToDelete = null }) {
                    Text("Cancel")
                }
            }
        )
    }
}

@Composable
fun LocationCard(
    location: StorageLocationEntity,
    itemCount: Int,
    depth: Int,
    onAddSubLocation: () -> Unit,
    onDelete: () -> Unit,
    onFilter: () -> Unit,
    isDragged: Boolean,
    isHovered: Boolean,
    onDragStart: () -> Unit,
    onDrag: (Offset, Offset) -> Unit,
    onDragEnd: () -> Unit,
    onDragCancel: () -> Unit,
    onGloballyPositioned: (Rect) -> Unit,
    modifier: Modifier = Modifier
) {
    var itemGlobalCenter by remember { mutableStateOf(Offset.Zero) }
    var dragOffset by remember { mutableStateOf(Offset.Zero) }

    val zIndex = if (isDragged) 10f else 0f
    val scale = if (isDragged) 1.05f else 1f
    val elevation = if (isDragged) 8.dp else 0.dp
    
    val backgroundColor = when {
        isHovered -> MaterialTheme.colorScheme.primaryContainer
        isDragged -> MaterialTheme.colorScheme.surfaceVariant
        depth > 0 -> MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.4f)
        else -> MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.8f)
    }

    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = backgroundColor),
        elevation = CardDefaults.cardElevation(defaultElevation = elevation),
        modifier = modifier
            .fillMaxWidth()
            .padding(start = (depth * 28).dp)
            .zIndex(zIndex)
            .graphicsLayer {
                scaleX = scale
                scaleY = scale
                if (isDragged) {
                    translationX = dragOffset.x
                    translationY = dragOffset.y
                }
            }
            .onGloballyPositioned { coordinates ->
                val bounds = coordinates.boundsInWindow()
                onGloballyPositioned(bounds)
                itemGlobalCenter = bounds.center
            }
            .clickable(onClick = onFilter)
            .pointerInput(location.id) {
                detectDragGesturesAfterLongPress(
                    onDragStart = { 
                        dragOffset = Offset.Zero
                        onDragStart() 
                    },
                    onDrag = { change, dragAmount ->
                        change.consume()
                        dragOffset += dragAmount
                        onDrag(dragAmount, itemGlobalCenter + dragOffset)
                    },
                    onDragEnd = {
                        dragOffset = Offset.Zero
                        onDragEnd()
                    },
                    onDragCancel = {
                        dragOffset = Offset.Zero
                        onDragCancel()
                    }
                )
            }
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(14.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = if (depth > 0) Icons.Default.SubdirectoryArrowRight else Icons.Default.Inbox,
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary,
                modifier = Modifier.size(24.dp)
            )
            Spacer(modifier = Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = location.name,
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold
                )
                if (location.notes.isNotBlank()) {
                    Text(
                        text = location.notes,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant
                    )
                }
                Text(
                    text = "$itemCount item(s) stored here (tap to view)",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.outline
                )
            }

            IconButton(onClick = onAddSubLocation, modifier = Modifier.size(36.dp)) {
                Icon(Icons.Default.Add, contentDescription = "Add sub-location", modifier = Modifier.size(18.dp))
            }
            IconButton(onClick = onDelete, modifier = Modifier.size(36.dp)) {
                Icon(Icons.Default.DeleteOutline, contentDescription = "Delete location", modifier = Modifier.size(18.dp))
            }
        }
    }
}

@Composable
fun AddLocationDialog(
    parentName: String?,
    onDismiss: () -> Unit,
    onConfirm: (name: String, notes: String) -> Unit
) {
    var name by remember { mutableStateOf("") }
    var notes by remember { mutableStateOf("") }

    AlertDialog(
        onDismissRequest = onDismiss,
        title = {
            Text(
                if (parentName != null) "Add Sub-location in \"$parentName\""
                else "Add Storage Location",
                fontWeight = FontWeight.Bold
            )
        },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    label = { Text("Location Name *") },
                    placeholder = { Text("e.g. Rolling Cart, Top Shelf, Basket A") },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth().testTag("location_name_input")
                )
                OutlinedTextField(
                    value = notes,
                    onValueChange = { notes = it },
                    label = { Text("Notes (Optional)") },
                    placeholder = { Text("e.g. In craft closet on right") },
                    modifier = Modifier.fillMaxWidth()
                )
            }
        },
        confirmButton = {
            Button(
                onClick = { onConfirm(name.trim(), notes.trim()) },
                enabled = name.isNotBlank(),
                modifier = Modifier.testTag("save_location_button")
            ) {
                Text("Save")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Cancel")
            }
        }
    )
}
