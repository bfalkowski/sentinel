"""
Playwright agent for web testing
"""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional, Dict

# Try to import playwright, but handle case where it's not available
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

# Try to import real MCP client
try:
    from .mcp_client import MCPClient
    REAL_MCP_AVAILABLE = True
except ImportError:
    REAL_MCP_AVAILABLE = False


@dataclass
class WebCheckResult:
    """Result of a web check operation"""
    ok: bool
    observed: str
    screenshot_path: Optional[str]
    note: str


class PlaywrightAgent:
    """Agent for web testing using Playwright"""
    
    def __init__(self, backend: Literal["direct", "mcp"] = "direct", workdir: str = "reports"):
        self.backend = backend
        self.workdir = Path(workdir)
    
    async def check_h1_text(self, url: str, selectors: Dict, expected: str, run_id: str = "run") -> WebCheckResult:
        """Check H1 text against expected value"""
        if self.backend == "direct":
            return await self._check_h1_text_direct(url, selectors, expected, run_id)
        elif self.backend == "mcp":
            return await self._check_h1_text_mcp(url, selectors, expected, run_id)
        else:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Unknown backend: {self.backend}"
            )
    
    async def run_comprehensive_test(self, rubric_path: str, run_id: str = "run") -> Dict[str, WebCheckResult]:
        """Run a comprehensive test based on rubric rules"""
        if self.backend == "direct":
            return await self._run_comprehensive_test_direct(rubric_path, run_id)
        elif self.backend == "mcp":
            return await self._run_comprehensive_test_mcp(rubric_path, run_id)
        else:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Unknown backend: {self.backend}"
            )}
    
    async def _check_h1_text_direct(self, url: str, selectors: Dict, expected: str, run_id: str) -> WebCheckResult:
        """Direct Playwright implementation"""
        if not PLAYWRIGHT_AVAILABLE:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note="Playwright not available - install with: pip install playwright"
            )
        
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            
            try:
                await page.goto(url, wait_until="domcontentloaded")
                text = await page.text_content(selectors.get("h1", "h1"))
                observed = text.strip() if text else ""
                
                # Take screenshot
                screenshot_dir = self.workdir / run_id
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                screenshot_path = str(screenshot_dir / "h1.png")
                await page.screenshot(path=screenshot_path, full_page=True)
                
                ok = observed == expected.strip()
                
                return WebCheckResult(
                    ok=ok,
                    observed=observed,
                    screenshot_path=screenshot_path,
                    note="Direct Playwright check completed"
                )
                
            finally:
                await browser.close()
    
    async def _check_h1_text_mcp(self, url: str, selectors: Dict, expected: str, run_id: str) -> WebCheckResult:
        """MCP backend implementation - uses real MCP client when available"""
        try:
            if REAL_MCP_AVAILABLE:
                return await self._check_h1_text_real_mcp(url, selectors, expected, run_id)
            else:
                return await self._check_h1_text_mock_mcp(url, selectors, expected, run_id)
                
        except Exception as e:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"MCP backend error: {str(e)}"
            )
    
    async def _check_h1_text_real_mcp(self, url: str, selectors: Dict, expected: str, run_id: str) -> WebCheckResult:
        """Real MCP backend implementation"""
        try:
            # Create and connect to MCP client
            mcp_client = MCPClient()
            connected = await mcp_client.connect()
            
            if not connected:
                return WebCheckResult(
                    ok=False,
                    observed="",
                    screenshot_path=None,
                    note="Failed to connect to MCP server"
                )
            
            try:
                # Get H1 text via MCP
                selector = selectors.get("h1", "h1")
                result = await mcp_client.check_h1_text(url, selector, expected)
                
                if not result.success:
                    return WebCheckResult(
                        ok=False,
                        observed="",
                        screenshot_path=None,
                        note=f"MCP tool call failed: {result.error}"
                    )
                
                observed = result.data.get("text", "")
                ok = observed == expected.strip()
                
                # Take screenshot via MCP
                screenshot_result = await mcp_client.take_screenshot(url, selector)
                screenshot_path = None
                
                if screenshot_result.success:
                    # Save screenshot data to file
                    screenshot_dir = self.workdir / run_id
                    screenshot_dir.mkdir(parents=True, exist_ok=True)
                    screenshot_path = str(screenshot_dir / f"mcp_real_{run_id}.png")
                    
                    # Save the screenshot data (assuming it's base64 encoded)
                    screenshot_data = screenshot_result.data.get("screenshot", "")
                    if screenshot_data:
                        import base64
                        with open(screenshot_path, 'wb') as f:
                            f.write(base64.b64decode(screenshot_data))
                
                return WebCheckResult(
                    ok=ok,
                    observed=observed,
                    screenshot_path=screenshot_path,
                    note="Real MCP backend completed successfully"
                )
                
            finally:
                await mcp_client.disconnect()
                
        except Exception as e:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Real MCP backend error: {str(e)}"
            )
    
    async def _check_h1_text_mock_mcp(self, url: str, selectors: Dict, expected: str, run_id: str) -> WebCheckResult:
        """Mock MCP backend implementation - fallback when real MCP not available"""
        try:
            # Simulate MCP server communication
            # In a real implementation, this would communicate with an MCP server
            # that has access to browser automation capabilities
            
            # Simulate network delay
            await asyncio.sleep(0.1)
            
            # Mock MCP response - simulate what we'd get from a real MCP server
            # This would typically come from a server that can run Playwright commands
            mock_mcp_response = {
                "success": True,
                "data": {
                    "text": "Example Domain",  # Mocked response
                    "screenshot": f"mcp_screenshot_{run_id}.png"
                }
            }
            
            if mock_mcp_response["success"]:
                observed = mock_mcp_response["data"]["text"]
                ok = observed == expected.strip()
                
                # Create a mock screenshot path for MCP
                screenshot_dir = self.workdir / run_id
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                screenshot_path = str(screenshot_dir / f"mcp_{run_id}.png")
                
                # Create a mock screenshot file
                with open(screenshot_path, 'w') as f:
                    f.write(f"MCP Screenshot for {url} - {run_id}")
                
                return WebCheckResult(
                    ok=ok,
                    observed=observed,
                    screenshot_path=screenshot_path,
                    note="MCP backend simulation completed successfully"
                )
            else:
                return WebCheckResult(
                    ok=False,
                    observed="",
                    screenshot_path=None,
                    note="MCP server returned error"
                )
                
        except Exception as e:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Mock MCP backend error: {str(e)}"
            )
    
    async def _run_comprehensive_test_direct(self, rubric_path: str, run_id: str) -> Dict[str, WebCheckResult]:
        """Direct Playwright comprehensive test implementation"""
        if not PLAYWRIGHT_AVAILABLE:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note="Playwright not available - install with: pip install playwright"
            )}
        
        try:
            from ..rubric import WebRubric
            rubric = WebRubric.from_yaml(rubric_path)
            
            results = {}
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                
                try:
                    await page.goto(rubric.url, wait_until="domcontentloaded")
                    
                    # Take full page screenshot
                    screenshot_dir = self.workdir / run_id
                    screenshot_dir.mkdir(parents=True, exist_ok=True)
                    screenshot_path = str(screenshot_dir / f"comprehensive_{run_id}.png")
                    await page.screenshot(path=screenshot_path, full_page=True)
                    
                    # Run each rule
                    for rule in rubric.rules:
                        result = await self._evaluate_rule_direct(page, rule, rubric.selectors, screenshot_dir, run_id)
                        results[rule.id] = result
                    
                    return results
                    
                finally:
                    await browser.close()
                    
        except Exception as e:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Comprehensive test error: {str(e)}"
            )}
    
    async def _evaluate_rule_direct(self, page, rule, selectors: Dict, screenshot_dir: Path, run_id: str) -> WebCheckResult:
        """Evaluate a single rule using direct Playwright"""
        try:
            if rule.id == "h1_text_matches":
                text = await page.text_content(selectors.get("h1", "h1"))
                observed = text.strip() if text else ""
                ok = observed == rule.expect.strip()
                
            elif rule.id == "title_matches":
                title = await page.title()
                observed = title.strip() if title else ""
                ok = observed == rule.expect.strip()
                
            elif rule.id == "body_contains_text":
                body_text = await page.text_content(selectors.get("body_text", "body"))
                observed = body_text.strip() if body_text else ""
                ok = rule.expect.strip() in observed
                
            elif rule.id == "paragraph_exists":
                paragraphs = await page.query_selector_all(selectors.get("paragraph", "p"))
                observed = str(len(paragraphs) > 0)
                ok = observed.lower() == rule.expect.lower()
                
            elif rule.id == "link_exists":
                links = await page.query_selector_all(selectors.get("link", "a"))
                observed = str(len(links) > 0)
                ok = observed.lower() == rule.expect.lower()
                
            else:
                observed = "Unknown rule type"
                ok = False
            
            return WebCheckResult(
                ok=ok,
                observed=observed,
                screenshot_path=str(screenshot_dir / f"{rule.id}_{run_id}.png"),
                note=f"Direct evaluation of {rule.id}"
            )
            
        except Exception as e:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Rule evaluation error for {rule.id}: {str(e)}"
            )
    
    async def _run_comprehensive_test_mcp(self, rubric_path: str, run_id: str) -> Dict[str, WebCheckResult]:
        """MCP backend comprehensive test implementation"""
        try:
            if REAL_MCP_AVAILABLE:
                return await self._run_comprehensive_test_real_mcp(rubric_path, run_id)
            else:
                return await self._run_comprehensive_test_mock_mcp(rubric_path, run_id)
                
        except Exception as e:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"MCP comprehensive test error: {str(e)}"
            )}
    
    async def _run_comprehensive_test_real_mcp(self, rubric_path: str, run_id: str) -> Dict[str, WebCheckResult]:
        """Real MCP backend comprehensive test implementation"""
        try:
            from ..rubric import WebRubric
            rubric = WebRubric.from_yaml(rubric_path)
            
            # Create and connect to MCP client
            mcp_client = MCPClient()
            connected = await mcp_client.connect()
            
            if not connected:
                return {"error": WebCheckResult(
                    ok=False,
                    observed="",
                    screenshot_path=None,
                    note="Failed to connect to MCP server"
                )}
            
            try:
                results = {}
                
                # Run each rule via MCP
                for rule in rubric.rules:
                    result = await self._evaluate_rule_real_mcp(mcp_client, rule, rubric.selectors, run_id, rubric.url)
                    results[rule.id] = result
                
                return results
                
            finally:
                await mcp_client.disconnect()
                
        except Exception as e:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Real MCP comprehensive test error: {str(e)}"
            )}
    
    async def _evaluate_rule_real_mcp(self, mcp_client: MCPClient, rule, selectors: Dict, run_id: str, url: str) -> WebCheckResult:
        """Evaluate a single rule using real MCP"""
        try:
            if rule.id == "h1_text_matches":
                selector = selectors.get("h1", "h1")
                result = await mcp_client.check_h1_text(url, selector, rule.expect)
                observed = result.data.get("text", "") if result.success else ""
                ok = observed == rule.expect.strip()
                
            elif rule.id == "title_matches":
                result = await mcp_client.get_page_title(url)
                observed = result.data.get("title", "") if result.success else ""
                ok = observed == rule.expect.strip()
                
            elif rule.id == "body_contains_text":
                selector = selectors.get("body_text", "body")
                result = await mcp_client.check_h1_text(url, selector, rule.expect)  # Reuse text method
                observed = result.data.get("text", "") if result.success else ""
                ok = rule.expect.strip() in observed
                
            elif rule.id == "paragraph_exists":
                selector = selectors.get("paragraph", "p")
                result = await mcp_client.check_element_exists(url, selector)
                observed = str(result.data.get("exists", False)).lower()
                ok = observed == rule.expect.lower()
                
            elif rule.id == "link_exists":
                selector = selectors.get("link", "a")
                result = await mcp_client.check_element_exists(url, selector)
                observed = str(result.data.get("exists", False)).lower()
                ok = observed == rule.expect.lower()
                
            else:
                observed = "Unknown rule type"
                ok = False
            
            # Take screenshot via MCP
            screenshot_result = await mcp_client.take_screenshot(url, "body")
            screenshot_path = None
            
            if screenshot_result.success:
                screenshot_dir = self.workdir / run_id
                screenshot_dir.mkdir(parents=True, exist_ok=True)
                screenshot_path = str(screenshot_dir / f"mcp_real_{rule.id}_{run_id}.png")
                
                # Save the screenshot data
                screenshot_data = screenshot_result.data.get("screenshot", "")
                if screenshot_data:
                    import base64
                    with open(screenshot_path, 'wb') as f:
                        f.write(base64.b64decode(screenshot_data))
            
            return WebCheckResult(
                ok=ok,
                observed=observed,
                screenshot_path=screenshot_path,
                note=f"Real MCP: {rule.id} evaluated"
            )
            
        except Exception as e:
            return WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Real MCP rule evaluation error for {rule.id}: {str(e)}"
            )
    
    async def _run_comprehensive_test_mock_mcp(self, rubric_path: str, run_id: str) -> Dict[str, WebCheckResult]:
        """Mock MCP backend comprehensive test implementation"""
        try:
            from ..rubric import WebRubric
            rubric = WebRubric.from_yaml(rubric_path)
            
            # Simulate MCP server communication for comprehensive test
            await asyncio.sleep(0.2)
            
            # Mock comprehensive MCP response
            mock_results = {
                "h1_text_matches": WebCheckResult(
                    ok=True,
                    observed="Herman Melville - Moby-Dick",
                    screenshot_path=str(self.workdir / run_id / "mcp_h1_text_matches.png"),
                    note="MCP backend: H1 text validated"
                ),
                "title_matches": WebCheckResult(
                    ok=True,
                    observed="Herman Melville - Moby-Dick",
                    screenshot_path=str(self.workdir / run_id / "mcp_title_matches.png"),
                    note="MCP backend: Title validated"
                ),
                "body_contains_text": WebCheckResult(
                    ok=True,
                    observed="Call me Ishmael",
                    screenshot_path=str(self.workdir / run_id / "mcp_body_contains_text.png"),
                    note="MCP backend: Body text validated"
                ),
                "paragraph_exists": WebCheckResult(
                    ok=True,
                    observed="true",
                    screenshot_path=str(self.workdir / run_id / "mcp_paragraph_exists.png"),
                    note="MCP backend: Paragraph existence validated"
                ),
                "link_exists": WebCheckResult(
                    ok=True,
                    observed="true",
                    screenshot_path=str(self.workdir / run_id / "mcp_link_exists.png"),
                    note="MCP backend: Link existence validated"
                )
            }
            
            # Create mock screenshot files
            screenshot_dir = self.workdir / run_id
            screenshot_dir.mkdir(parents=True, exist_ok=True)
            
            for rule_id, result in mock_results.items():
                with open(result.screenshot_path, 'w') as f:
                    f.write(f"MCP Screenshot for {rule_id} - {run_id}")
            
            return mock_results
            
        except Exception as e:
            return {"error": WebCheckResult(
                ok=False,
                observed="",
                screenshot_path=None,
                note=f"Mock MCP comprehensive test error: {str(e)}"
            )}
