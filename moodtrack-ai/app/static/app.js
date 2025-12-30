/**
 * MoodTrack AI - Frontend JavaScript
 * Handles all UI interactions and API calls
 */

// Analyze and save journal entry
async function analyzeAndSave() {
    const text = document.getElementById('text').value.trim();
    const mode = document.getElementById('mode').value;
    const resultDiv = document.getElementById('result');
    
    // Validate input
    if (!text) {
        alert('Please write something in your journal entry!');
        return;
    }
    
    try {
        // Show loading state
        resultDiv.classList.remove('hidden');
        document.getElementById('emotion-label').textContent = 'Analyzing...';
        document.getElementById('emotion-score').textContent = '';
        document.getElementById('tags-list').innerHTML = '';
        
        // Make API call with selected AI mode in header
        const response = await fetch('/api/journal', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-AI-Mode': mode  // Send AI mode as custom header
            },
            body: JSON.stringify({ text: text })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Display results
        displayResult(data);
        
        // Clear textarea
        document.getElementById('text').value = '';
        
        // Refresh recent entries and stats
        await loadRecent();
        await loadStats();
        
    } catch (error) {
        console.error('Error:', error);
        alert('Error analyzing entry. Please try again.');
        resultDiv.classList.add('hidden');
    }
}

// Display analysis result
function displayResult(data) {
    const emotionLabel = document.getElementById('emotion-label');
    const emotionScore = document.getElementById('emotion-score');
    const tagsList = document.getElementById('tags-list');
    
    // Set emotion with emoji
    const emotionEmoji = getEmotionEmoji(data.emotion_label);
    emotionLabel.textContent = `${emotionEmoji} ${data.emotion_label}`;
    
    // Set score (percentage)
    const scorePercent = (data.emotion_score * 100).toFixed(1);
    emotionScore.textContent = `${scorePercent}%`;
    
    // Display tags
    if (data.tags && data.tags.length > 0) {
        tagsList.innerHTML = data.tags.map(tag => 
            `<span class="tag">${tag}</span>`
        ).join('');
    } else {
        tagsList.innerHTML = '<span class="no-tags">No tags detected</span>';
    }
}

// Load recent entries
async function loadRecent() {
    const container = document.getElementById('recent-entries');
    
    try {
        // Show loading
        container.innerHTML = '<p class="loading">Loading entries...</p>';
        
        // Fetch recent entries (limit to 10)
        const response = await fetch('/api/journal?limit=10');
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const entries = await response.json();
        
        // Display entries
        if (entries.length === 0) {
            container.innerHTML = '<p class="placeholder">No entries yet. Write your first journal entry above!</p>';
            return;
        }
        
        container.innerHTML = entries.map(entry => {
            const date = new Date(entry.created_at).toLocaleString();
            const preview = entry.text.length > 100 
                ? entry.text.substring(0, 100) + '...' 
                : entry.text;
            const emotionEmoji = getEmotionEmoji(entry.emotion_label);
            const tags = entry.tags && entry.tags.length > 0 
                ? entry.tags.map(tag => `<span class="tag-small">${tag}</span>`).join('')
                : '';
            
            return `
                <div class="entry-item">
                    <div class="entry-header">
                        <span class="entry-emotion">${emotionEmoji} ${entry.emotion_label}</span>
                        <span class="entry-date">${date}</span>
                    </div>
                    <div class="entry-preview">${preview}</div>
                    ${tags ? `<div class="entry-tags">${tags}</div>` : ''}
                </div>
            `;
        }).join('');
        
    } catch (error) {
        console.error('Error:', error);
        container.innerHTML = '<p class="error">Error loading entries. Please try again.</p>';
    }
}

// Load statistics summary
async function loadStats() {
    const container = document.getElementById('stats-summary');
    
    try {
        // Show loading
        container.innerHTML = '<p class="loading">Loading statistics...</p>';
        
        // Fetch stats
        const response = await fetch('/api/stats/summary');
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const stats = await response.json();
        
        // Display stats in a readable format
        let html = '<div class="stats-grid">';
        
        // Total entries
        html += `
            <div class="stat-item">
                <div class="stat-label">Total Entries</div>
                <div class="stat-value">${stats.total_entries}</div>
            </div>
        `;
        
        // Most common emotion
        if (stats.most_common_emotion) {
            const emotionEmoji = getEmotionEmoji(stats.most_common_emotion);
            html += `
                <div class="stat-item">
                    <div class="stat-label">Most Common Emotion</div>
                    <div class="stat-value">${emotionEmoji} ${stats.most_common_emotion}</div>
                </div>
            `;
        }
        
        html += '</div>';
        
        // Emotion counts
        if (stats.emotion_counts && Object.keys(stats.emotion_counts).length > 0) {
            html += '<div class="stat-section"><h4>Emotion Distribution</h4><ul class="emotion-list">';
            for (const [emotion, count] of Object.entries(stats.emotion_counts)) {
                const emotionEmoji = getEmotionEmoji(emotion);
                html += `<li>${emotionEmoji} ${emotion}: <strong>${count}</strong></li>`;
            }
            html += '</ul></div>';
        }
        
        // Most common tags
        if (stats.most_common_tags && stats.most_common_tags.length > 0) {
            html += '<div class="stat-section"><h4>Top Tags</h4><div class="tags-list">';
            stats.most_common_tags.forEach(tag => {
                html += `<span class="tag">${tag}</span>`;
            });
            html += '</div></div>';
        }
        
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Error:', error);
        container.innerHTML = '<p class="error">Error loading statistics. Please try again.</p>';
    }
}

// Get emoji for emotion
function getEmotionEmoji(emotion) {
    const emojiMap = {
        'joy': '😊',
        'happy': '😊',
        'sadness': '😢',
        'sad': '😢',
        'anger': '😠',
        'angry': '😠',
        'fear': '😨',
        'fearful': '😨',
        'surprise': '😲',
        'surprised': '😲',
        'disgust': '🤢',
        'neutral': '😐',
        'love': '❤️',
        'anxious': '😰',
        'anxiety': '😰',
        'excited': '🤩',
        'grateful': '🙏',
        'stressed': '😣'
    };
    
    return emojiMap[emotion.toLowerCase()] || '💭';
}

// Load recent entries on page load
window.addEventListener('DOMContentLoaded', () => {
    loadRecent();
    loadStats();
});

