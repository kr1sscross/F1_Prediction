import Select, {
  components,
  type DropdownIndicatorProps,
} from "react-select";

type CircuitOption = {
  value: string;
  label: string;
};

type CircuitSelectProps = {
  circuitOptions: CircuitOption[];

  selectedCircuit: string;
  selectedGrandPrix: string;

  circuitSearch: string;
  isCircuitMenuOpen: boolean;

  setSelectedCircuit: (value: string) => void;
  setSelectedGrandPrix: (value: string) => void;

  setCircuitSearch: (value: string) => void;
  setIsCircuitMenuOpen: (value: boolean) => void;
};

function CircuitDropdownIndicator(
  props: DropdownIndicatorProps<CircuitOption, false>
) {
  return (
    <components.DropdownIndicator
      {...props}
      innerProps={{
        ...props.innerProps,
        onMouseDown: (event) => {
          event.preventDefault();
          event.stopPropagation();

          props.selectProps.onMenuOpen?.();
        },
      }}
    />
  );
}

function CircuitSelect({
  circuitOptions,

  selectedCircuit,
  selectedGrandPrix,

  circuitSearch,
  isCircuitMenuOpen,

  setSelectedCircuit,
  setSelectedGrandPrix,

  setCircuitSearch,
  setIsCircuitMenuOpen,
}: CircuitSelectProps) {
  return (
    <Select<CircuitOption, false>
      className="circuit-select"
      classNamePrefix="circuit-select"

      placeholder=""

      inputValue={circuitSearch}

      onFocus={() => {
        if (circuitSearch.length > 0) {
          setIsCircuitMenuOpen(true);
        }
      }}

      onMenuOpen={() => {
        setIsCircuitMenuOpen(true);
      }}

      onMenuClose={() => {
        setIsCircuitMenuOpen(false);
        setCircuitSearch("");
      }}

      onBlur={() => {
        setIsCircuitMenuOpen(false);
        setCircuitSearch("");
      }}

      onInputChange={(value, actionMeta) => {
        if (actionMeta.action === "input-change") {
          setCircuitSearch(value);
          setIsCircuitMenuOpen(value.length > 0);
        }
      }}

      menuIsOpen={isCircuitMenuOpen}

      isSearchable
      openMenuOnClick={false}

      components={{
        DropdownIndicator: CircuitDropdownIndicator,
      }}

      options={circuitOptions}

      value={
        selectedCircuit && selectedGrandPrix
          ? {
              value: selectedCircuit,
              label: selectedGrandPrix,
            }
          : null
      }

      onChange={(option) => {
        setSelectedCircuit(option?.value ?? "");
        setSelectedGrandPrix(option?.label ?? "");

        setCircuitSearch("");

        setIsCircuitMenuOpen(false);
      }}
    />
  );
}

export default CircuitSelect;