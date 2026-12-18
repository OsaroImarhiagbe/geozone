import { ArrowUpIcon, ChevronDownIcon } from "lucide-react";

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuLabel,
  DropdownMenuRadioGroup,
  DropdownMenuRadioItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton,
  InputGroupTextarea,
} from "@/components/ui/input-group";

export default function ChatInput() {
  return (
    <InputGroup>
      <InputGroupTextarea placeholder="Ask the agent to change your code..." />
      <InputGroupAddon align="block-end">
        <DropdownMenu>
          <DropdownMenuTrigger render={<InputGroupButton size="sm" />}>
            GPT-5
            <ChevronDownIcon />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start">
            <DropdownMenuRadioGroup>
              <DropdownMenuGroup>
                <DropdownMenuLabel>OpenAI</DropdownMenuLabel>
                <DropdownMenuRadioItem value="gpt-5" closeOnClick>
                  GPT-5
                </DropdownMenuRadioItem>
                <DropdownMenuRadioItem value="gpt-5-mini" closeOnClick>
                  GPT-5 mini
                </DropdownMenuRadioItem>
              </DropdownMenuGroup>
            </DropdownMenuRadioGroup>
          </DropdownMenuContent>
        </DropdownMenu>
        <DropdownMenu>
          <DropdownMenuTrigger render={<InputGroupButton size="sm" />}>
            Medium
            <ChevronDownIcon />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="start">
            <DropdownMenuRadioGroup>
              <DropdownMenuRadioItem value="low" closeOnClick>
                Low
              </DropdownMenuRadioItem>
              <DropdownMenuRadioItem value="medium" closeOnClick>
                Medium
              </DropdownMenuRadioItem>
              <DropdownMenuRadioItem value="high" closeOnClick>
                High
              </DropdownMenuRadioItem>
            </DropdownMenuRadioGroup>
          </DropdownMenuContent>
        </DropdownMenu>
        <InputGroupButton type="submit" variant="default" className="ml-auto">
          <ArrowUpIcon />
        </InputGroupButton>
      </InputGroupAddon>
    </InputGroup>
  );
}
