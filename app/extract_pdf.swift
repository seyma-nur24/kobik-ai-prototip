import Foundation
import PDFKit

guard CommandLine.arguments.count > 1 else {
    fputs("PDF path is required\n", stderr)
    exit(2)
}
let fileURL = URL(fileURLWithPath: CommandLine.arguments[1])
guard let document = PDFDocument(url: fileURL) else {
    fputs("Could not open PDF\n", stderr)
    exit(3)
}
var pages: [String] = []
for index in 0..<document.pageCount {
    if let page = document.page(at: index), let text = page.string, !text.isEmpty {
        pages.append(text)
    }
}
print(pages.joined(separator: "\n\n"))
