async function searchBooks() {
    const query = document.getElementById('searchInput').value;
    const response = await fetch(`/api/books?search=${encodeURIComponent(query)}`);
    const books = await response.json();
    
    const tbody = document.getElementById('booksTableBody');
    tbody.innerHTML = ''; 
    
    books.forEach(book => {
        const row = `
            <tr>
                <td>${book.title}</td>
                <td>${book.author}</td>
                <td>${book.isbn}</td>
                <td><a href="/student/order/${book.id}" class="btn">Брондауға өтінім беру</a></td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}