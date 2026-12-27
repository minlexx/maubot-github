# github - A maubot plugin to act as a GitHub client and webhook receiver.
# Copyright (C) 2020 Tulir Asokan
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
from typing import Callable, List, Optional

from ..util import contrast, hex_to_rgb


class TemplateUtil:
    contrast_threshold = 4.5
    white_rgb = (1, 1, 1)
    white_hex = "ffffff"
    black_hex = "000000"
    default_max_body_length = 200
    default_max_commit_length = 72

    def __init__(
        self,
        max_body_length: Optional[int] = default_max_body_length,
        max_commit_length: Optional[int] = default_max_commit_length,
    ) -> None:
        self.max_body_length = max_body_length
        self.max_commit_length = max_commit_length

    @staticmethod
    def _truncate(text: str, max_len: Optional[int]) -> str:
        """Truncate text to max_len characters. A limit of None or <= 0 disables truncation."""
        if max_len is None or max_len <= 0 or len(text) <= max_len:
            return text
        return text[:max_len].rstrip() + "…"

    def truncate_body(self, body: Optional[str]) -> str:
        """Truncate comment, issue/PR description or review text for display."""
        if not body:
            return ""
        return self._truncate(body.strip(), self.max_body_length)

    @classmethod
    def contrast_fg(cls, color: str) -> str:
        return (
            cls.white_hex
            if contrast(hex_to_rgb(color), cls.white_rgb) >= cls.contrast_threshold
            else cls.black_hex
        )

    def cut_message(self, message: str, max_len: Optional[int] = None) -> str:
        """Show only the first line of a commit message, truncated to max_len characters."""
        if not message:
            return ""
        if max_len is None:
            max_len = self.max_commit_length
        message = message.strip()
        first_line, newline, _ = message.partition("\n")
        if not newline:
            return self._truncate(first_line, max_len)
        truncated = self._truncate(first_line, max_len)
        if truncated == first_line:
            return first_line + " […]"
        return truncated

    @staticmethod
    def ref_type(ref: str) -> str:
        if ref.startswith("refs/heads/"):
            return "branch"
        elif ref.startswith("refs/tags/"):
            return "tag"
        else:
            return "ref"

    @staticmethod
    def ref_name(ref: str) -> str:
        return ref.split("/", 2)[2]

    @staticmethod
    def ref_is_personal(ref: str) -> bool:
        # Detect personal branches
        # return True if branch name contains '/', like in
        #     "refs/heads/username/some-branch"
        return "/" in ref.split("/", 2)[2]

    @staticmethod
    def join_human_list(
        data: List[str],
        *,
        joiner: str = ", ",
        final_joiner: str = " and ",
        mutate: Callable[[str], str] = lambda val: val,
    ) -> str:
        if not data:
            return ""
        elif len(data) == 1:
            return mutate(data[0])
        return joiner.join(mutate(val) for val in data[:-1]) + final_joiner + mutate(data[-1])
