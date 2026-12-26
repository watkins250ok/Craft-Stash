import re
with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'r') as f:
    text = f.read()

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

with open('app/src/main/java/com/example/ui/ideas/IdeasScreen.kt', 'w') as f:
    f.write(text)
