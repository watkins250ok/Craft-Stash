import re
with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'r') as f:
    text = f.read()

# 1. Add viewingGalleryItem and additionalImagePicker
insert_idx = text.find('var showAddGalleryDialog')
text = text[:insert_idx] + '''var viewingGalleryItem by remember { mutableStateOf<InspirationGalleryItemEntity?>(null) }
    
    val additionalImagePicker = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.PickMultipleVisualMedia()
    ) { uris ->
        if (uris.isNotEmpty() && viewingGalleryItem != null) {
            coroutineScope.launch {
                val newPaths = uris.mapNotNull { uri -> com.example.data.photo.PhotoManager.savePhotoFromUri(context, uri) }
                if (newPaths.isNotEmpty()) {
                    val item = viewingGalleryItem!!
                    val additionalPhotos = try {
                        val array = org.json.JSONArray(item.additionalPhotosJson.ifBlank { "[]" })
                        List(array.length()) { array.getString(it) }
                    } catch (e: Exception) {
                        emptyList<String>()
                    }
                    val newPhotos = additionalPhotos + newPaths
                    val newJson = org.json.JSONArray(newPhotos).toString()
                    val updated = item.copy(additionalPhotosJson = newJson)
                    viewModel.updateGalleryItem(updated)
                    viewingGalleryItem = updated
                }
            }
        }
    }
    
    ''' + text[insert_idx:]

# 2. Add viewingGalleryItem dialog before Add Gallery Dialog
insert_idx = text.find('    // Add Gallery Item Dialog')

text = text[:insert_idx] + '''    if (viewingGalleryItem != null) {
        val item = viewingGalleryItem!!
        val additionalPhotos = remember(item.additionalPhotosJson) {
            try {
                val array = org.json.JSONArray(item.additionalPhotosJson.ifBlank { "[]" })
                List(array.length()) { array.getString(it) }
            } catch (e: Exception) {
                emptyList<String>()
            }
        }

        AlertDialog(
            onDismissRequest = { viewingGalleryItem = null },
            title = {
                Text("Inspiration Details", fontWeight = FontWeight.Bold)
            },
            text = {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .verticalScroll(rememberScrollState()),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(200.dp)
                            .clip(RoundedCornerShape(8.dp))
                    ) {
                        CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
                    }
                    
                    if (item.notes.isNotBlank()) {
                        Text("Notes: ${item.notes}", style = MaterialTheme.typography.bodyMedium)
                    }

                    if (item.sourceUrl.isNotBlank()) {
                        Text(
                            text = "Source: ${item.sourceUrl}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.clickable {
                                try {
                                    val intent = Intent(Intent.ACTION_VIEW, item.sourceUrl.toUri())
                                    context.startActivity(intent)
                                } catch (_: Exception) {}
                            }
                        )
                    }

                    if (item.tags.isNotBlank()) {
                        @OptIn(ExperimentalLayoutApi::class)
                        FlowRow(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.forEach { tag ->
                                CraftTagChip(tag)
                            }
                        }
                    }

                    HorizontalDivider(modifier = Modifier.padding(vertical = 8.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text("Additional Photos", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                        IconButton(onClick = {
                            additionalImagePicker.launch(
                                PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)
                            )
                        }) {
                            Icon(Icons.Default.AddAPhoto, contentDescription = "Add Photos")
                        }
                    }

                    if (additionalPhotos.isNotEmpty()) {
                        LazyRow(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            items(additionalPhotos) { photoUri ->
                                Box(
                                    modifier = Modifier
                                        .size(100.dp)
                                        .clip(RoundedCornerShape(8.dp))
                                ) {
                                    CraftPhotoThumbnail(photoUri = photoUri, modifier = Modifier.fillMaxSize())
                                    IconButton(
                                        onClick = {
                                            val newPhotos = additionalPhotos - photoUri
                                            val newJson = org.json.JSONArray(newPhotos).toString()
                                            val updated = item.copy(additionalPhotosJson = newJson)
                                            viewModel.updateGalleryItem(updated)
                                            viewingGalleryItem = updated
                                        },
                                        modifier = Modifier
                                            .align(Alignment.TopEnd)
                                            .padding(4.dp)
                                            .size(24.dp)
                                            .background(Color.Black.copy(alpha = 0.5f), CircleShape)
                                    ) {
                                        Icon(Icons.Default.Close, contentDescription = "Remove photo", tint = Color.White, modifier = Modifier.size(12.dp))
                                    }
                                }
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(8.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceEvenly
                    ) {
                        IconButton(
                            onClick = {
                                editingGalleryItem = item
                                newGalleryPhotoUri = item.photoUri
                                newGallerySourceUrl = item.sourceUrl
                                newGalleryNotes = item.notes
                                newGallerySelectedTags = item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.toSet()
                                newGalleryNewTagInput = ""
                                showAddGalleryDialog = true
                                viewingGalleryItem = null
                            }
                        ) {
                            Icon(Icons.Default.Edit, contentDescription = "Edit")
                        }

                        IconButton(
                            onClick = {
                                viewModel.deleteGalleryItem(item)
                                viewingGalleryItem = null
                            }
                        ) {
                            Icon(Icons.Default.Delete, contentDescription = "Delete", tint = MaterialTheme.colorScheme.error)
                        }
                        
                        Button(
                            onClick = {
                                viewModel.prepareProjectFromGallery(item)
                                onNavigateToAddProject()
                                viewingGalleryItem = null
                            }
                        ) {
                            Icon(Icons.Default.DesignServices, null, modifier = Modifier.size(16.dp))
                            Spacer(modifier = Modifier.width(4.dp))
                            Text("To Project")
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { viewingGalleryItem = null }) {
                    Text("Close")
                }
            }
        )
    }

''' + text[insert_idx:]

# 3. Clean up the masonry and thumbnail cards to remove the buttons
start = text.find('fun GalleryThumbnailCard(')
end = text.find('fun GalleryMasonryCard(')
text = text[:start] + '''fun GalleryThumbnailCard(
    item: InspirationGalleryItemEntity,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        shape = RoundedCornerShape(10.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f)),
        modifier = modifier
            .fillMaxWidth()
            .aspectRatio(1f)
            .clickable(onClick = onClick)
    ) {
        Box(modifier = Modifier.fillMaxSize()) {
            CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
''' + text[end:]

start = text.find('fun GalleryMasonryCard(')
end = text.find('fun InspirationSourceCard(')

text = text[:start] + '''fun GalleryMasonryCard(
    item: InspirationGalleryItemEntity,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant.copy(alpha = 0.5f)),
        modifier = modifier.fillMaxWidth().clickable(onClick = onClick)
    ) {
        Column {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(200.dp)
            ) {
                CraftPhotoThumbnail(photoUri = item.photoUri, modifier = Modifier.fillMaxSize())
            }

            Column(modifier = Modifier.padding(10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                if (item.notes.isNotBlank()) {
                    Text(
                        text = item.notes,
                        style = MaterialTheme.typography.bodySmall,
                        maxLines = 3,
                        overflow = TextOverflow.Ellipsis
                    )
                }

                if (item.sourceUrl.isNotBlank()) {
                    Text(
                        text = item.sourceUrl,
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.primary,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis
                    )
                }

                if (item.tags.isNotBlank()) {
                    FlowRow(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(4.dp)
                    ) {
                        item.tags.split(",").map { it.trim() }.filter { it.isNotBlank() }.forEach { tag ->
                            CraftTagChip(tag)
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
''' + text[end:]

# 4. In the main screen, update the onClick for the cards
text = text.replace('onConvertToProject = {\n                                                        viewModel.prepareProjectFromGallery(item)\n                                                        onNavigateToAddProject()\n                                                    },\n                                                    onDelete = { viewModel.deleteGalleryItem(item) }', 'onClick = { viewingGalleryItem = item }')

# 5. Fix the tag filter to be a dropdown instead of horizontal scroll
start = text.find('if (allGalleryTags.isNotEmpty()) {')
end = text.find('if (filteredGalleryItems.isEmpty()) {')

text = text[:start] + '''if (allGalleryTags.isNotEmpty()) {
                            var tagDropdownExpanded by remember { mutableStateOf(false) }
                            Box(modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp)) {
                                OutlinedButton(onClick = { tagDropdownExpanded = true }) {
                                    Icon(Icons.Default.FilterList, contentDescription = "Filter by Tags", modifier = Modifier.size(16.dp))
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(if (selectedGalleryTagFilter == null) "All Tags" else selectedGalleryTagFilter!!)
                                }
                                DropdownMenu(
                                    expanded = tagDropdownExpanded,
                                    onDismissRequest = { tagDropdownExpanded = false }
                                ) {
                                    DropdownMenuItem(
                                        text = { Text("All Tags") },
                                        onClick = {
                                            selectedGalleryTagFilter = null
                                            tagDropdownExpanded = false
                                        }
                                    )
                                    allGalleryTags.forEach { tag ->
                                        DropdownMenuItem(
                                            text = { Text(tag) },
                                            onClick = {
                                                selectedGalleryTagFilter = tag
                                                tagDropdownExpanded = false
                                            }
                                        )
                                    }
                                }
                            }
                        }

                        ''' + text[end:]

# Add imports if missing
if 'import androidx.compose.ui.draw.clip' not in text:
    text = text.replace('import androidx.compose.ui.Modifier\n', 'import androidx.compose.ui.Modifier\nimport androidx.compose.ui.draw.clip\n')
if 'import org.json.JSONArray' not in text:
    text = text.replace('import java.util.UUID\n', 'import java.util.UUID\nimport org.json.JSONArray\n')

with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'w') as f:
    f.write(text)
