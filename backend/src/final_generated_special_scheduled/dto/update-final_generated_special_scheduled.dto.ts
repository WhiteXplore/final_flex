import { PartialType } from '@nestjs/swagger';
import { CreateFinalGeneratedSpecialScheduledDto } from './create-final_generated_special_scheduled.dto';

export class UpdateFinalGeneratedSpecialScheduledDto extends PartialType(CreateFinalGeneratedSpecialScheduledDto) {}
